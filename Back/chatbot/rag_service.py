import os
import pickle
import faiss
import numpy as np
from openai import OpenAI

# GMS API 설정
GMS_KEY = "S14P02BB07-5982fd55-0703-4657-81e8-4520fcd608d6"
GMS_BASE_URL = "https://gms.ssafy.io/gmsapi/api.openai.com/v1"

# OpenAI 클라이언트 초기화
client = OpenAI(
    api_key=GMS_KEY,
    base_url=GMS_BASE_URL
)

# FAISS 인덱스 경로 (현재 파일 기준: .../chatbot/rag_service.py) -> 부모(Back)/../DB
# 기존 ssafyapp과 깊이가 같으므로 그대로 사용 가능
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, '..', 'DB')
FAISS_INDEX_PATH = os.path.join(DB_PATH, 'index.faiss')
METADATA_PATH = os.path.join(DB_PATH, 'index.pkl')

class RAGService:
    def __init__(self):
        self.index = None
        self.metadata = None
        self.load_index()
    
    def load_index(self):
        """FAISS 인덱스와 메타데이터 로드"""
        try:
            # FAISS 인덱스 로드
            if not os.path.exists(FAISS_INDEX_PATH):
                print(f"❌ FAISS 인덱스 파일을 찾을 수 없습니다: {FAISS_INDEX_PATH}")
                return
                
            self.index = faiss.read_index(FAISS_INDEX_PATH)
            
            # 메타데이터 로드
            if not os.path.exists(METADATA_PATH):
                print(f"❌ 메타데이터 파일을 찾을 수 없습니다: {METADATA_PATH}")
                return
            
            try:
                with open(METADATA_PATH, 'rb') as f:
                    data = pickle.load(f)
                    
                    # 데이터가 리스트인지 확인
                    if isinstance(data, list):
                        self.metadata = data
                    # langchain FAISS 객체인 경우 docstore에서 문서 추출
                    elif hasattr(data, 'docstore'):
                        # LangChain FAISS 객체 구조 처리
                        self.metadata = [doc.page_content for doc in data.docstore._dict.values()]
                    # 딕셔너리인 경우
                    elif isinstance(data, dict):
                        if 'documents' in data:
                            self.metadata = data['documents']
                        elif 'texts' in data:
                            self.metadata = data['texts']
                        else:
                            self.metadata = list(data.values())
                    # 튜플인 경우 (보통 (docstore, index_to_docstore_id))
                    elif isinstance(data, tuple):
                        print(f"ℹ️ 튜플 데이터 감지: 길이 {len(data)}")
                        found_docs = False
                        
                        # Langchain InMemoryDocstore 구조 확인
                        # data[0]이 docstore 객체일 가능성 높음
                        for item in data:
                            # _dict 속성이 있는 경우 (InMemoryDocstore)
                            if hasattr(item, '_dict') and isinstance(item._dict, dict):
                                print("ℹ️ InMemoryDocstore 구조 감지")
                                docs = []
                                for doc in item._dict.values():
                                    if hasattr(doc, 'page_content'):
                                        docs.append(doc.page_content)
                                    else:
                                        docs.append(str(doc))
                                self.metadata = docs
                                found_docs = True
                                break
                            
                            # 리스트인 경우
                            if isinstance(item, list) and len(item) > 0:
                                self.metadata = item
                                found_docs = True
                                break
                                
                            # 딕셔너리인 경우
                            elif isinstance(item, dict):
                                if 'documents' in item:
                                    self.metadata = item['documents']
                                    found_docs = True
                                    break
                        
                        if not found_docs:
                            print("⚠️ 튜플 내에서 문서 데이터를 찾을 수 없습니다.")
                            self.metadata = []
                
                print(f"✅ RAG 인덱스 로드 완료: {self.index.ntotal}개 벡터, {len(self.metadata)}개 문서")
            except ImportError as e:
                print(f"❌ 필수 라이브러리 누락: {e}")
                print("pip install langchain langchain-community 명령어를 실행해주세요.")
                self.metadata = []
            except Exception as e:
                print(f"❌ 메타데이터 로드 실패: {e}")
                self.metadata = []
                
        except Exception as e:
            print(f"❌ RAG 인덱스 로드 실패: {e}")
            self.index = None
            self.metadata = None
    
    def get_embedding(self, text):
        """텍스트를 임베딩 벡터로 변환"""
        try:
            response = client.embeddings.create(
                model="text-embedding-3-large",
                input=text
            )
            return np.array(response.data[0].embedding, dtype=np.float32)
        except Exception as e:
            print(f"임베딩 생성 실패: {e}")
            return None
    
    def search(self, query, k=7):
        """쿼리와 유사한 문서 검색"""
        if self.index is None:
            return []
        
        # 쿼리 임베딩 생성
        query_embedding = self.get_embedding(query)
        if query_embedding is None:
            return []
        
        # FAISS 검색
        query_embedding = query_embedding.reshape(1, -1)
        distances, indices = self.index.search(query_embedding, k)
        
        # 검색 결과 반환
        results = []
        for i, idx in enumerate(indices[0]):
            if self.metadata and idx < len(self.metadata):
                doc_text = self.metadata[idx]
                # 문서가 객체인 경우 텍스트 추출
                if hasattr(doc_text, 'page_content'):
                    doc_text = doc_text.page_content
                elif not isinstance(doc_text, str):
                    doc_text = str(doc_text)
                
                results.append({
                    'text': doc_text,
                    'distance': float(distances[0][i])
                })
        
        return results
    
    def generate_response(self, query, context_docs, user_context=None):
        """RAG 기반 응답 생성"""
        # 컨텍스트 구성
        # 정확도를 위해 상위 7개 문서 사용 및 길이 제한 완화
        optimized_docs = context_docs[:7]  # 상위 7개 사용
        context = "\n\n".join([doc['text'][:2000] for doc in optimized_docs])  # 각 문서 최대 2000자
        
        # 사용자 컨텍스트 프롬프트 구성
        user_info_section = ""
        if user_context:
            user_info_section = f"""
[사용자 개인 데이터 (최우선 참조)]
{user_context}

지침: 위 [사용자 개인 데이터]는 사용자의 실제 기록입니다. "내 점수", "내 출결", "내 일정" 등 사용자의 정보를 묻는 질문에는 반드시 위 데이터를 기반으로 답변해야 합니다. 문서의 일반적인 규정보다 이 개인 데이터를 우선시하세요.
"""

        # 프롬프트 구성
        messages = [
            {
                "role": "developer",
                "content": "당신은 SSAFY 교육생을 돕는 AI 비서입니다. 사용자의 질문에 대해 문서에서 찾은 핵심 정보만 간결하고 명확하게 답변하세요. 불필요한 배경 설명이나 질문과 직접 관련 없는 정보는 제외하세요."
            },
            {
                "role": "user",
                "content": f"""다음은 SSAFY 관련 문서입니다:

{context}
{user_info_section}

질문: {query}

위 문서를 참고하여 질문에 대한 답변만 핵심적으로 작성해주세요."""
            }
        ]
        
        try:
            # GMS API 직접 호출 (requests 사용)
            import requests
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GMS_KEY}"
            }
            
            payload = {
                "model": "gpt-5-nano",
                "messages": messages,
                # "max_completion_tokens": 300
            }
            
            response = requests.post(
                f"{GMS_BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=45  # 타임아웃 45초로 연장
            )
            
            if response.status_code != 200:
                print(f"❌ API 오류: {response.text}")
                return f"죄송합니다. API 오류가 발생했습니다. ({response.status_code})"
            
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            if not content:
                return "죄송합니다. AI가 응답을 생성하지 못했습니다."
                
            return content
        except Exception as e:
            print(f"❌ GPT 응답 생성 실패: {e}")
            return f"죄송합니다. 에러가 발생했습니다: {str(e)}"
    
    def chat(self, query, user_context=None):
        """전체 RAG 파이프라인"""
        # 1. 유사 문서 검색
        docs = self.search(query, k=7)
        
        # 2. GPT로 응답 생성 (문서가 없어도 사용자 컨텍스트가 있으면 응답 가능하도록 수정)
        if not docs and not user_context:
            return "죄송합니다. 관련 정보를 찾을 수 없습니다."
            
        response = self.generate_response(query, docs, user_context)
        
        return response

# 싱글톤 인스턴스
rag_service = RAGService()
