# Code Dependency Map

Code Dependency Map은 Python 프로젝트의 구조를 AST(Abstract Syntax Tree) 기반으로 분석하여 **파일, 클래스, 함수 간의 관계**를 시각적으로 표현하는 코드 분석 도구입니다. 프로젝트를 브라우저에서 선택하면 서버로 전송하여 의존성, 코드 메트릭, 순환 의존성, 변경 영향도 등을 분석하고 D3.js를 이용해 인터랙티브 그래프로 시각화합니다.

---

# 실행

## Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

테스트 실행

```powershell
pip install -r requirements-dev.txt
pytest -q
```

---

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

프로덕션 빌드

```powershell
npm run build
```

브라우저 스모크 테스트

```powershell
$env:PROJECT_DIR="분석할 프로젝트 경로"
npm run test:e2e
```

브라우저에서

```
http://localhost:5173
```

에 접속합니다.

---

# 주요 기능

## 프로젝트 분석

* Python 프로젝트 폴더 선택
* `.py` 파일 자동 탐색
* `.git`, `venv`, `.venv`, `__pycache__`, `node_modules`, `dist`, `build` 등 제외
* AST 기반 코드 분석

---

## 파일 관계 분석

* 프로젝트 내부 import 관계 분석
* `import`
* `from ... import ...`
* 파일 간 의존 그래프 생성
* 의존 파일 / 피의존 파일 확인

---

## 클래스 분석

* 클래스 자동 탐색
* 클래스별 메서드 추출
* 클래스 내부 함수 구조 표시
* 클래스 상속(Inheritance) 관계 분석 및 시각화

---

## 함수 분석

* 프로젝트 내 모든 함수 추출
* 클래스 메서드와 일반 함수 구분
* 함수 호출(Call Graph) 분석
* 함수 간 호출 관계 시각화

---

## 코드 메트릭

파일별

* 코드 줄 수(LOC)
* 함수 개수
* 클래스 개수
* Import 개수

등을 제공합니다.

---

## 프로젝트 분석 기능

* NetworkX 기반 순환 의존성 탐지
* 변경 영향도 분석
* 역방향 그래프 탐색
* 의존성 구조 확인

---

## 시각화

D3.js 기반 인터랙티브 그래프

지원 기능

* Force Graph
* 파일 보기(File View)
* 함수 보기(Function View)
* 확대 / 축소
* 드래그
* 검색
* 자동 레이아웃

---

# 사용 방법

1. Backend와 Frontend를 실행합니다.
2. 브라우저에서 `http://localhost:5173`에 접속합니다.
3. **프로젝트 선택** 버튼을 눌러 Python 프로젝트 폴더를 선택합니다.
4. 프로젝트가 자동으로 서버에 업로드되고 AST 분석이 시작됩니다.
5. 분석이 완료되면 그래프가 생성됩니다.

### 파일 보기(File View)

* 파일 간 import 관계 확인
* 의존 파일 확인
* 피의존 파일 확인

### 함수 보기(Function View)

* 클래스와 함수의 계층 구조 확인
* 클래스 내부 메서드 확인
* 함수 호출 관계(Call Graph) 확인
* 클래스 상속 관계 확인

노드를 클릭하면

* 상세 정보
* 코드 메트릭
* 연결된 노드
* 의존 관계

등을 확인할 수 있습니다.

---

# API

## Health Check

```
GET /api/health
```

---

## 프로젝트 분석

```
POST /api/analyze
```

### Request

* `files`
* `paths`

multipart/form-data 형식으로 전송합니다.

---

# 사용 기술

### Backend

* Python
* FastAPI
* AST
* NetworkX

### Frontend

* React
* TypeScript
* D3.js
* Vite

---

# 분석 대상

현재 지원

* Python 프로젝트

분석 내용

* 파일 간 Import 관계
* 클래스 간 상속 관계
* 클래스와 메서드 관계
* 함수 호출(Call Graph)
* 코드 메트릭
* 순환 의존성
* 변경 영향도 분석

---

# 향후 확장 예정

* 변수 참조 분석
* 패키지 단위 의존성 분석
* Git 변경 이력 연동
* UML 클래스 다이어그램 생성
* 함수 복잡도(Cyclomatic Complexity) 분석
* 다중 언어(Java, C++, JavaScript) 지원
