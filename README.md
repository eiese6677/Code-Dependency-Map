# Code Dependency Map

Code Dependency Map은 Python 프로젝트를 AST(Abstract Syntax Tree) 기반으로 분석하여 **파일, 클래스, 함수 간의 관계와 코드 품질 정보를 시각화하는 코드 분석 도구**입니다.

프로젝트를 브라우저에서 선택하면 서버에서 정적 분석을 수행하고, 파일 의존성, 함수 호출 관계, 클래스 구조, 코드 메트릭, 변경 영향도, 코드 품질 개선 사항 등을 D3.js 기반 인터랙티브 그래프로 제공합니다.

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

브라우저 접속:

```
http://localhost:5173
```

---

# 주요 기능

## 프로젝트 분석

* Python 프로젝트 폴더 선택
* `.py` 파일 자동 탐색
* 불필요한 디렉터리 제외

제외 대상:

* `.git`
* `venv`
* `.venv`
* `__pycache__`
* `node_modules`
* `dist`
* `build`

AST 기반 정적 분석으로 프로젝트 구조를 추출합니다.

---

# 의존성 분석

## 파일 관계 분석

* 프로젝트 내부 import 관계 분석
* `import`
* `from ... import ...`
* 파일 간 Dependency Graph 생성
* 의존 파일 / 피의존 파일 확인
* 순환 의존성 탐지

분석 정보:

* Fan-in
* Fan-out
* Dependency Depth
* 변경 영향도(Impact Analysis)

---

# 클래스 분석

* 클래스 자동 탐색
* 클래스별 메서드 분석
* 클래스 내부 함수 구조 표시
* 클래스 상속 관계 분석

지원 기능:

* 클래스 상속 그래프
* 클래스별 메서드 개수 분석
* 클래스 구조 시각화

---

# 함수 분석

* 프로젝트 내 모든 함수 추출
* 클래스 메서드와 일반 함수 구분
* 함수 호출(Call Graph) 분석
* 함수 간 호출 관계 시각화

제공 정보:

* 함수 위치
* 코드 길이
* 호출 관계
* 호출되는 횟수
* 호출하는 함수

---

# 코드 메트릭

파일별 코드 품질 정보를 제공합니다.

지원 Metric:

* LOC(Line Of Code)
* 함수 개수
* 클래스 개수
* Import 개수
* 평균 함수 길이
* 함수 크기 분석

---

# 코드 품질 분석

프로젝트 구조를 분석하여 개선이 필요한 부분을 자동 탐지합니다.

탐지 항목:

## Unused Function

호출되지 않는 함수를 탐지합니다.

예:

```
No incoming calls detected.
```

---

## High Fan-in

많은 파일에서 참조되는 파일을 탐지합니다.

예:

```
Referenced by 15 files.
```

---

## Deep Dependency

의존성 깊이가 너무 깊은 구조를 탐지합니다.

예:

```
Dependency depth = 7.
```

---

## Deep Inheritance

상속 깊이가 과도한 구조를 탐지합니다.

예:

```
Inheritance depth = 5.
```

---

## God Class

메서드가 지나치게 많은 클래스를 탐지합니다.

예:

```
25 methods.
```

---

## Isolated File

프로젝트 내 다른 파일과 연결되지 않은 파일을 탐지합니다.

---

탐지된 문제는 상세 패널에서 확인할 수 있습니다.

제공 정보:

* 문제 종류
* 심각도
* 대상 파일/함수
* 설명
* 분석 근거(Evidence)

---

# 시각화

D3.js 기반 Interactive Graph를 제공합니다.

지원 기능:

* Force Graph
* File View
* Function View
* 확대 / 축소
* 노드 드래그
* 검색
* 자동 레이아웃

---

# 사용 방법

1. Backend와 Frontend를 실행합니다.
2. 브라우저에서 `http://localhost:5173` 접속
3. **프로젝트 선택** 버튼 클릭
4. Python 프로젝트 선택
5. 서버에서 AST 분석 실행
6. 분석 결과와 그래프 확인

---

# View Mode

## File View

파일 단위 구조를 표시합니다.

확인 가능:

* Import 관계
* 의존 파일
* 피의존 파일
* 변경 영향도

---

## Function View

함수와 클래스 구조를 표시합니다.

확인 가능:

* 클래스 내부 메서드
* 함수 호출 관계(Call Graph)
* 클래스 상속 관계
* 함수별 품질 문제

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

Request:

multipart/form-data

필드:

* `files`
* `paths`

---

# 사용 기술

## Backend

* Python
* FastAPI
* AST
* NetworkX

## Frontend

* React
* TypeScript
* D3.js
* Vite

---

# 분석 대상

현재 지원:

* Python 프로젝트

분석 내용:

* 파일 Import 관계
* 클래스 구조
* 클래스 상속 관계
* 클래스-메서드 관계
* 함수 호출(Call Graph)
* 코드 Metric
* 순환 의존성
* 변경 영향도 분석
* 코드 품질 분석
* 개선 추천 사항 생성

---

# 향후 확장 예정

* 변수 참조 분석
* 패키지 단위 Dependency 분석
* Git 변경 이력 연동
* UML 클래스 다이어그램 생성
* Cyclomatic Complexity 분석
* 다중 언어 지원

  * Java
  * C++
  * JavaScript
