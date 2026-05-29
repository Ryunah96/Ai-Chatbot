# Ai-Chatbot (Pierce)

RAG 기반 AI 챗봇을 중심으로 한 풀스택 웹 애플리케이션입니다. Django REST + LangChain/LangGraph + OpenAI 백엔드와 Vue 3 프론트엔드로 구성되며, 사용자 인증·커뮤니티·알고리즘 학습 기능을 함께 제공합니다.

## ✨ 주요 기능

- **AI 챗봇** — FAISS 벡터 스토어 + LangChain/LangGraph 기반 RAG 파이프라인으로 문서를 검색해 답변
- **사용자 계정** — 회원가입/로그인(JWT), 마이페이지, 칭호 기능
- **커뮤니티** — 게시판, 인기/베스트 글
- **알고리즘 / 학습** — 알고리즘 문제 풀이 및 학습 관련 페이지

## 🛠 기술 스택

### Backend (`Back/`)
- Python / Django 5.2 · Django REST Framework
- LangChain · LangGraph · OpenAI
- FAISS (`faiss-cpu`) 벡터 검색 — 인덱스는 `DB/`(`index.faiss`, `index.pkl`)
- 인증: PyJWT · CORS: django-cors-headers
- 기본 DB: SQLite (`db.sqlite3`)

### Frontend (`Front/`)
- Vue 3 · Vite · Vue Router
- Axios · lucide-vue-next

### Infra
- Docker · Docker Compose · Nginx (프론트 정적 서빙 + 리버스 프록시)

## 📁 프로젝트 구조

```
PJT/
├── Back/              # Django 백엔드
│   ├── pierce/        # 프로젝트 설정 (settings, wsgi, urls)
│   ├── accounts/      # 사용자 인증/프로필
│   ├── chatbot/       # AI 챗봇 / RAG
│   ├── community/     # 커뮤니티 게시판
│   ├── academics/     # 학습/알고리즘
│   ├── manage.py
│   └── requirements.txt
├── Front/             # Vue 3 + Vite 프론트엔드
│   └── src/
│       ├── views/     # ChatBot, Code, Home, StudentRegister
│       ├── components/ stores/ router/ api/
├── DB/                # FAISS 벡터 인덱스 (index.faiss, index.pkl)
├── docker-compose.yml
└── DEPLOY.md          # AWS EC2 + Docker 배포 가이드
```

## 🚀 시작하기

### 1) 사전 준비
- Python 3.11+, Node.js 18+
- OpenAI API 키 등 환경 변수를 담은 `.env` 파일 (보안상 git 미포함)

### 2) 백엔드 실행

```bash
cd Back
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver  # http://localhost:8000
```

### 3) 프론트엔드 실행

```bash
cd Front
npm install
npm run dev   # http://localhost:5173
```

### 4) Docker로 한 번에 실행

```bash
docker compose up -d --build
# frontend: http://localhost  (80)
# backend : http://localhost:8000
```

자세한 EC2 배포 방법은 [DEPLOY.md](DEPLOY.md)를 참고하세요.

## 🔑 환경 변수 (예시)

`Back/` 에 `.env` 파일을 생성합니다.

```env
OPENAI_API_KEY=your-openai-api-key
SECRET_KEY=your-django-secret-key
DEBUG=True
```

> `.env` 등 민감 정보 파일은 저장소에 포함되지 않으므로 직접 생성해야 합니다.
