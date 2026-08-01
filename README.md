# Code Dependency Map

Python 프로젝트 폴더를 브라우저에서 선택하면 파일을 서버로 전송해 AST 기반 import 관계,
파일 메트릭, 순환 의존성, 변경 영향 범위를 시각화하는 MVP입니다.

## 실행

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

테스트는 `pip install -r requirements-dev.txt` 후 `pytest -q`로 실행합니다.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

프로덕션 빌드는 `npm run build`, 브라우저 스모크 테스트는 서버 실행 후
`$env:PROJECT_DIR="분석할 폴더"; npm run test:e2e`로 확인할 수 있습니다.

브라우저에서 `http://localhost:5173`을 열고 **프로젝트 선택**으로 Python 프로젝트
폴더를 선택합니다. 프론트엔드 개발 서버는 `/api` 요청을 FastAPI로 프록시합니다.

## MVP 기능

- 폴더 내 `.py` 파일 탐색 (`.git`, 가상환경, 캐시, 빌드 산출물 제외)
- `ast.Import`, `ast.ImportFrom` 기반 프로젝트 내부 import 해석
- 코드 줄/함수/클래스/import 수 메트릭
- D3 force graph, 줌·드래그·검색·맞춤
- 파일 상세 정보, 의존/피의존 파일
- NetworkX 기반 순환 의존성 탐지
- 역방향 그래프 탐색 기반 변경 영향도

## API

- `GET /api/health`
- `POST /api/analyze` — multipart `files`와 동일 순서의 JSON 문자열 `paths`
