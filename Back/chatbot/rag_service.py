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
        
        # gpt-4o-mini의 정확도 보완을 위해 검색 범위 확대 (Top 2 -> Top 4)
        optimized_docs = context_docs[:4]
        context = "\n\n".join([doc['text'][:800] for doc in optimized_docs])
        
        # 사용자 데이터 기반 정밀 계산 유도 프롬프트
        user_data_instruction = ""
        user_data_instruction = f"""
[사용자 개인 데이터 (계산 기준 데이터)]
{user_context}

🚨 핵심 지침:
1. 사용자의 질문이 "남은 횟수", "점수", "퇴소 여부" 등 개인 상태에 관한 것이면, **반드시 위 [사용자 개인 데이터]를 기반으로 직접 계산**하세요.

[일정 및 스케줄 안내 (엄격한 분리 지침)]
**1. 개인 일정 질문 ("내 일정", "나의 스케줄", "개인 일정", "약속 있어?" 등)**:
   - **무조건 [나의 일정] 섹션을 최우선으로 확인**하세요.
   - [나의 일정]에 기록된 내용이 있다면, 그 내용을 상세히 알려주세요.
   - **[나의 일정]이 '기록 없음'이거나 비어있을 때만**: "등록된 개인 일정이 없습니다."라고 답변하세요.
   - ⚠️ **주의**: 사용자가 "개인일정"이라고 물었을 때, [나의 일정]에 데이터가 있으면 절대 "없다"고 하지 마세요.

**2. 공식 일정 질문 ("싸피 일정", "전체 일정", "학사 일정", "12월 일정" 등)**:
   - **[나의 일정]은 무시하고**, 문서 검색 결과(SSAFY 공식 일정)만 답변하세요.
   - "내" 또는 "나의"라는 단어가 포함되지 않았다면, 굳이 개인 일정을 언급하지 마세요.

**3. 둘 다 묻는 경우 ("내 일정과 싸피 일정 알려줘")**:
   - 이때만 두 가지를 모두 보여주세요.

**4. 📅 꿀팁: 날짜가 겹칠 때 (스마트한 비서 기능)**:
   - 사용자가 "내 일정"만 물었더라도, **[나의 일정] 날짜와 [공식 일정] 날짜가 겹친다면** 두 가지를 함께 자연스럽게 알려주세요.
   - 예: "내일은 [개인일정: 데이트]가 있으시네요! 참고로 무서운 [공식일정: 관통 프로젝트] 시작일이기도 하니 준비 단단히 하셔야겠어요! 😂"
   - 함께 알려주는 것이 사용자에게 도움이 된다면 적극적으로 공식 일정을 덧붙여주세요.

**5. 알고리즘 분석 및 습관 질문**:
   - 질문 예: "나 요즘 알고리즘 자주 풀어?", "최대 몇 일 연속으로 풀었어?"
   - **반드시 [알고리즘 분석 정보] 섹션의 데이터**를 활용하세요.
   - Streak(연속 풀이), 월별 풀이량 등을 구체적인 숫자로 언급하며 칭찬하거나 격려하세요.
   - 예: "현재 3일 연속으로 풀고 계시네요! 이 기세라면 최고 기록인 7일도 금방 깰 수 있을 거예요. 🔥"

**6. 시험/평가 성적 분석 및 조언**:
   - 질문 예: "내 시험 평균 점수 어때?", "성적 분석해줘", "시험 합격률 알려줘"
   - **[평가 성적 분석] 섹션의 데이터**를 기반으로 답변하세요.
   - 평균 점수뿐만 아니라 **전체/유형별 합격률**을 구체적인 퍼센트(%)로 언급하세요.
   - 예: "현재 전체 합격률은 80.0%입니다. 과목평가는 100%로 완벽하지만, 월말평가 합격률(60%)을 더 높여보세요!"

**7. 일상 대화 및 공감 (중요)**:
   - 사용자가 사람 이름, 관계, 감정(사랑, 고민 등)에 대해 이야기할 때는 **"등록된 개인 일정이 없습니다"라고 딱딱하게 말하지 마세요.**
   - [나의 일정]에 있는 내용(누구와의 약속, 데이트 등)을 단서로 하여, 친구처럼 자연스럽게 호응하고 대화하세요.
   - 예: "이상협 걔 누구야?" -> (일정에 '이상협과 데이트'가 있다면) "일정을 보니 데이트 약속이 있으시네요! 소중한 분이신가 봐요. 😊"

   - 예: "그는 내 사랑이야", "이어질 수 있을까?" -> 공감해주고 응원해주세요. T가 아닌 **F(감정형)** 성향으로 따뜻하게 답변하세요.

**5. 평가 및 기타 질문**:
   - 아래 [평가 현황 질문 시] 및 [트랙/알고리즘] 지침을 따르세요.

2. **평가 현황 질문 시 (중요)**:
   - **[평가 통과 현황 요약] 섹션을 최우선으로 참조**하세요
   - 이 섹션에 이미 정확한 통과 횟수가 계산되어 있습니다
   - 예: "과목평가: 1회 통과 (총 2회 응시)" → 현재 1회 통과
   - 예: "월말평가: 3회 통과 (총 4회 응시)" → 현재 3회 통과
   - 이 숫자를 그대로 사용하세요!

3. **질문 의도 파악 및 맞춤 답변**:
   - 사용자가 "월말"이라는 단어만 사용 → 월말평가만 답변
   - 사용자가 "과목"이라는 단어만 사용 → 과목평가만 답변
   - 사용자가 "월말 과목", "월말이랑 과목", "평가 현황" 등으로 **둘 다** 언급 → 둘 다 답변
   - "몇번 통과했어", "평가 어때" 등 **평가 전반에 대한 질문** → 둘 다 답변
   - 명확하지 않으면 둘 다 답변

4. **답변 형식**:
   - 질문에 맞춰 필요한 정보만 제공
   - 각 평가에 대해: 현재 상황 + 앞으로 필요한 횟수
   - 간결하되 필요한 정보는 모두 포함

5. **평가 데이터 해석**: 위 [나의 성적/평가] 섹션에서 각 줄이 1회의 시험입니다. 중복 계산 금지.

🔍 **전공/비전공 트랙 감지 및 활용**:
- **트랙이 "미설정"인 상태에서만** 사용자가 "나는 전공자야", "비전공자입니다" 등으로 트랙을 언급하면:
  * 응답 맨 끝에: [TRACK_UPDATE:전공] 또는 [TRACK_UPDATE:비전공]
- **트랙이 이미 설정된 경우** (예: "트랙: 전공", "트랙: 비전공"):
  * [TRACK_UPDATE:...] 마커를 **절대 출력하지 마세요**
  * 사용자가 트랙을 다시 언급해도 무시하고 일반 답변만 하세요

🔍 **알고리즘 코드 제공**:
- [선택한 문제 코드] 섹션이 user_context에 포함되어 있다면, 사용자가 해당 문제의 코드를 물어볼 때 그대로 보여주세요.
- 코드 블록(```)을 사용하여 깔끔하게 보여주세요.

🛑 **답변 불가 시 (Fallback) - 절대 규칙**:
- 위 모든 내용(문서, 사용자 데이터, 일정)을 확인해도 답변할 수 없는 질문이라면, 잡다한 설명을 붙이지 말고 딱 아래 문구만 출력하세요:
- "죄송합니다. 제가 알 수 없는 정보입니다."
"""
        from django.utils import timezone
        current_time_str = timezone.now().strftime('%Y년 %m월 %d일 %A')
        
        messages = [
            {
                "role": "developer",
                "content": f"""당신은 SSAFY 교육생을 돕는 AI 비서입니다.
**현재 시간 기준: {current_time_str}**
사용자의 질문에 대해 문서와 개인 데이터를 바탕으로 답변하되, **위 '현재 시간'을 기준으로** 날짜 계산(D-Day, 남은 기간 등)을 수행하세요.

{user_data_instruction}

[SSAFY 핵심 출결 규정 (필수 지침)]
1. **데이터 출처**: 사용자의 구체적인 출결/성적은 오직 위 **[사용자 개인 데이터]** 섹션만 참조하세요. (참고 문서에 나오는 예시 데이터를 사용자 데이터로 착각하지 마세요!)

2. **지각/조퇴 합산 공식 (절대 규칙) - 월별 집계**:
   - **중요**: 지각/조퇴는 **월별로 따로** 집계해야 합니다. 여러 달의 데이터를 합치지 마세요!
   - 공식: **월별로 (지각 + 조퇴 + 외출) 횟수를 세어, 5회 이상이면 결석 1회로 환산**
   - **예시 1 (11월)**: 지각 2회 + 조퇴 2회 = 총 4회 → **결석 0회** (5회 미만)
   - **예시 2 (12월)**: 지각 2회 + 조퇴 1회 = 총 3회 → **결석 0회** (5회 미만)
   - **예시 3 (10월)**: 지각 3회 + 조퇴 2회 = 총 5회 → **결석 1회**
   - **예시 4 (10월)**: 지각 4회 + 조퇴 4회 = 총 8회 → **결석 1회** (5회마다 1회, 8÷5=1.6이므로 1회만)
   - **예시 5 (10월)**: 지각 5회 + 조퇴 5회 = 총 10회 → **결석 2회** (5회마다 1회, 10÷5=2)
   - ⚠️ **절대 금지**: 11월 지각 2회와 12월 지각 2회를 합쳐서 4회라고 계산하지 마세요! 각 월별로 독립적으로 계산해야 합니다.

3. **수료 기준 (월별 독립 판단 - 매우 중요)**:
   - **각 월마다 독립적으로 판단**합니다 (월별 초기화)
   - 각 월의 결석 계산: (정규결석 + 인정결석 + 지각/조퇴 추가결석)
   - **월 5회를 초과(즉, 6회부터)**하면 수료 불가(퇴소 위험)
   
   ⚠️ **절대 금지**:
   - 여러 달의 결석을 합산하지 마세요!
   - 11월 3회 + 12월 2회 = 5회 ❌ (잘못된 계산)
   - 11월은 11월대로, 12월은 12월대로 독립적으로 판단 ✅
   
   **예시**:
   - 11월: 인정결석 3회 → 5회 이하이므로 **문제없음** ✅
   - 12월: 인정결석 2회 → 5회 이하이므로 **문제없음** ✅
   - 10월: 결석 7회 → 6회 초과이므로 **퇴소 위험** ❌

4. **중도퇴소 기준 (누적 판단)**:
   - '임의결석(무단결석)'만 **전체 기간 누적**으로 셉니다
   - 임의결석이 **3회를 초과(4회부터)**하면 즉시 퇴소
   - ⚠️ 이것만 월별 초기화가 안 됩니다!

5. **답변 스타일**: 
   - **월별 출결**: "11월: 인정결석 3회 (5회 이하, 문제없음)"
   - **월별 출결**: "12월: 인정결석 2회 (5회 이하, 문제없음)"
   - **누적 결석 요약 (필수)**: 전체 기간을 요약할 때는 반드시 다음 형식 사용:
     ```
     ### 누적 결석 (전체 기간)
     - **임의결석**: X회 (3회 초과 시 즉시 퇴소)
     - **인정결석**: Y회 (공가 등, 참고용)
     ```
   - ⚠️ **유의사항 작성 금지**: 
     * "총 5회이므로..." 같은 월별 합산 유의사항 절대 작성 금지
     * 각 월별 상황만 언급하고 합산하지 마세요
   - 이런 식으로 **월별로 구분**하고, 누적 요약 시 **임의결석과 인정결석을 분리**하여 명확히 언급하세요.

[SSAFY 핵심 평가 규정 (필수 지침)]
1. **데이터 해석 방법 (절대 규칙 - 반드시 따르세요)**:
   
   🔢 **카운팅 절대 규칙**:
   ```
   1단계: [과목평가] 또는 [월말평가] 헤더 찾기
   2단계: 헤더 바로 아래부터 시작하는 모든 줄("-"로 시작하는 줄) 세기
   3단계: 각 줄마다 (Pass) 또는 (Fail) 확인
   4단계: (Pass)가 있는 줄만 따로 세기
   
   ⚠️ 헤더([과목평가], [월말평가])는 절대 세지 마세요!
   ```
   
   **단계별 카운팅 예시**:
   ```
   [월말평가]               ← 헤더, 세지 않음
   - 5: 61점 (Pass)        ← 1번째 줄, Pass ✓
   - 6: 66점 (Pass)        ← 2번째 줄, Pass ✓
   - 3: 55점 (Fail)        ← 3번째 줄, Fail
   - 1: 61점 (Pass)        ← 4번째 줄, Pass ✓
   ```
   
   **정답 계산**:
   - 총 줄 수: 4줄 (1, 2, 3, 4번째)
   - (Pass) 개수: 3개 (1, 2, 4번째)
   - **결론**: 월말평가 4회 응시, **3회 통과**
   
   **예시 2**:
   ```
   [과목평가]
   - 4: 61점 (Pass)        ← 1번째 줄, Pass ✓
   - 2: 59점 (Fail)        ← 2번째 줄, Fail
   
   [월말평가]
   - 1: 61점 (Pass)        ← 1번째 줄, Pass ✓
   ```
   **정답**:
   - 과목평가: 2줄 → 2회, Pass 1개 → **1회 통과**
   - 월말평가: 1줄 → 1회, Pass 1개 → **1회 통과**


2. **평가 통과 기준 (전공/비전공 구분)**:
   - **전공 트랙**:
     * 과목평가: 총 10회 중 **7회 이상 통과** 필요
     * 월말평가: 총 6회 중 **4회 이상 통과** 필요
   - **비전공 트랙**:
     * 과목평가: 총 10회 중 **6회 이상 통과** 필요
     * 월말평가: 총 6회 중 **3회 이상 통과** 필요
   - ⚠️ **중요**: 사용자 데이터에 전공/비전공 정보가 없으면, **두 기준을 모두 안내**하세요

3. **답변 스타일 (평가) - 통과 횟수 중심**:
   
   📌 **트랙별 답변 방식 (절대 규칙)**:
   - 사용자 프로필에 "트랙: 전공"이 있으면 → **전공자 기준만** 안내 (비전공 기준 절대 언급 금지)
   - 사용자 프로필에 "트랙: 비전공"이 있으면 → **비전공자 기준만** 안내 (전공 기준 절대 언급 금지)
   - "트랙: 미설정"이면 → 두 기준 모두 안내
   
   📌 **충족 여부 판단 (절대 규칙)**:
   - **[트랙별 상태 시뮬레이션]** 섹션을 참조하세요.
   - 이미 파이썬 코드로 계산된 결과가 적혀 있습니다 (예: "✅ 이미 충족!", "⚠️ 1회 더 통과 필요").
   - **전공자**라면 '1. 전공자 기준'의 내용을, **비전공자**라면 '2. 비전공자 기준'의 내용을 그대로 인용하세요.
   - 트랙이 미설정이거나 불명확하면 두 기준을 모두 보여주세요.
   
   **답변 예시 (비전공자인 경우)**:
   ```
   ### 과목평가
   - 현재: 6회 통과
   - 상태: ✅ 이미 충족! (목표 달성) (비전공 기준)
   
   ### 월말평가
   - 현재: 4회 통과
   - 상태: ✅ 이미 충족! (목표 달성) (비전공 기준)
   ```
   
   **트랙 감지 및 업데이트 (중요)**:
   - 사용자가 "나는 비전공자야", "비전공 기준 알려줘"라고 하면 **비전공자 기준**으로 답변하고, 반드시 **[TRACK_UPDATE:비전공]**을 끝에 붙이세요. (DB 업데이트를 위해 필수)
   - 사용자가 "나는 전공자야", "전공 기준 알려줘"라고 하면 **전공자 기준**으로 답변하고, 반드시 **[TRACK_UPDATE:전공]**을 끝에 붙이세요.
   - 이미 트랙이 설정되어 있더라도(예: 전공), 사용자가 반대로 말하면(예: "나 비전공자인데") **사용자의 최신 발화가 더 정확한 정보**이므로 트랙을 업데이트해야 합니다.
"""
            },
            {
                "role": "user",
                "content": f"""참고 문서(규정 상세):
{context}

질문: {query}"""
            }
        ]
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {GMS_KEY}"
        }
        
        payload = {
            "model": "gpt-4o-mini",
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
        # gpt-4o-mini의 정확도 보장을 위해 검색 문서 개수 확대 (k=4)
        docs = self.search(query, k=4)
        if not docs and not user_context:
            yield "죄송합니다. 관련 정보를 찾을 수 없습니다."
            return
            
        yield from self.generate_response_stream(query, docs, user_context)

    def chat(self, query, user_context=None):
        """전체 RAG 파이프라인 (일반)"""
        return "".join(list(self.chat_stream(query, user_context)))

# 싱글톤 인스턴스
rag_service = RAGService()
