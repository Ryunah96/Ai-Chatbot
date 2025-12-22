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
    
    def generate_response_stream(self, query, context_docs, user_context=None):
        """RAG 기반 스트리밍 응답 생성 (requests 사용)"""
        import requests
        import json
        
        optimized_docs = context_docs[:2]
        context = "\n\n".join([doc['text'][:800] for doc in optimized_docs])
        
        user_info_section = ""
        if user_context:
            user_info_section = f"""
[사용자 개인 데이터 (최우선 참조)]
{user_context}

지침: 위 [사용자 개인 데이터]는 사용자의 실제 기록입니다. "내 점수", "내 출결", "내 일정" 등 사용자의 정보를 묻는 질문에는 반드시 위 데이터를 기반으로 답변해야 합니다. 문서의 일반적인 규정보다 이 개인 데이터를 우선시하세요.
"""

        messages = [
            {
                "role": "developer",
                "content": """당신은 SSAFY 교육생을 돕는 AI 비서입니다. 
사용자의 질문에 대해 문서와 개인 데이터를 바탕으로 답변하되, 아래 **SSAFY 핵심 출결 규정**을 최우선으로 적용하여 정확하게 계산하세요.

[SSAFY 핵심 출결 규정 (필수 지침)]
1. 중도퇴소 기준: 임의결석(무단결석)이 **3회를 초과**하는 경우, 즉 **4번째 임의결석이 발생하는 즉시** 제적 및 중도퇴소 처리됩니다. (3회까지는 허용되나 경고 대상입니다.)
   - 주의: 사용자 기록에 단순히 '결석'이라고 표기된 것은 모두 '임의결석'으로 간주하여 계산하세요.
2. 출결 합산: 지각, 조퇴, 외출을 합산하여 **3회 누적될 때마다 결석 1회**로 간주합니다.
3. 수료 기준(월 단위): 공가, 사유결석, 임의결석을 모두 포함하여 **한 달간 총 결석이 5회를 초과**하면 수료가 불가능합니다.
4. 답변 시 주의: "앞으로 몇 번 더 하면"과 같은 질문에 대해, 현재 기록을 바탕으로 남은 횟수를 정확히 계산하여 'N번째에 퇴소'임을 명시하세요.
5. **최우선 순위**: 사용자의 출결 상태, 점수, 일정 등 개인적인 상태에 대한 질문은 아래 제공되는 **[사용자 개인 데이터]**를 가장 먼저 참조하세요. 일반적인 규정 문서를 검색하는 시간을 줄여 더 빠르게 답변해야 합니다.
"""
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
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {GMS_KEY}"
        }
        
        payload = {
            "model": "gpt-5-nano",
            "messages": messages,
            "stream": True
        }
        
        try:
            response = requests.post(
                f"{GMS_BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
                stream=True,
                timeout=30  # 사용자 요청에 따라 30초로 조정
            )
            
            if response.status_code != 200:
                yield "응답이 지연되고 있습니다. 조금 더 구체적으로 질문하시거나 잠시 후 다시 시도해 주세요."
                return

            for line in response.iter_lines():
                if line:
                    line_text = line.decode('utf-8')
                    if line_text.startswith('data: '):
                        data_str = line_text[6:]
                        if data_str == '[DONE]':
                            break
                        try:
                            data_json = json.loads(data_str)
                            chunk = data_json['choices'][0]['delta'].get('content', '')
                            if chunk:
                                yield chunk
                        except Exception:
                            continue
                            
        except requests.exceptions.Timeout:
            yield "응답 시간이 초과되었습니다. 조금 더 구체적으로 질문하시거나 잠시 후 다시 시도해 주세요."
        except Exception as e:
            print(f"❌ GPT 스트리밍 응답 생성 실패: {e}")
            yield "죄송합니다. 현재 응답이 지연되고 있습니다. 잠시 후 다시 시도해 주세요."

    def generate_response(self, query, context_docs, user_context=None):
        """RAG 기반 일반 응답 생성 (기존 호환용)"""
        # 기존 로직을 리스트로 수집하여 단일 문자열로 반환
        return "".join(list(self.generate_response_stream(query, context_docs, user_context)))
    
    def chat_stream(self, query, user_context=None):
        """전체 RAG 파이프라인 (스트리밍)"""
        docs = self.search(query, k=2)
        if not docs and not user_context:
            yield "죄송합니다. 관련 정보를 찾을 수 없습니다."
            return
            
        yield from self.generate_response_stream(query, docs, user_context)

    def chat(self, query, user_context=None):
        """전체 RAG 파이프라인 (일반)"""
        return "".join(list(self.chat_stream(query, user_context)))

# 싱글톤 인스턴스
rag_service = RAGService()
