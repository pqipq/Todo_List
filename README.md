# Todo List 웹 애플리케이션
Python Flask와 SQLite를 활용하여 만든 Todo List 웹 애플리케이션입니다.
사용자는 할 일을 등록, 조회, 수정, 삭제할 수 있으며 완료 처리와 검색 기능도 사용할 수 있습니다.

## 주요 기능
* 할 일 등록
* 할 일 전체 조회
* 완료 / 미완료 상태 변경
* 할 일 수정 및 삭제
* 제목 또는 설명 검색
* 우선순위 설정
* 마감일 관리
* 마감일이 지난 할 일 조회

## 사용 기술
* Python
* Flask
* SQLite
* HTML
* CSS
* JavaScript
* Fetch API

## 프로젝트 구조
```text
todo-list/
├── app.py
├── database.py
├── models.py
├── repository.py
├── schema.sql
├── requirements.txt
├── static/
│   ├── style.css
│   └── todo.js
└── templates/
    └── index.html
```

## 데이터베이스 구조
할 일 정보는 SQLite의 `todos` 테이블에 저장됩니다.
```sql
CREATE TABLE IF NOT EXISTS todos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    due_date TEXT,
    priority INTEGER NOT NULL DEFAULT 2 CHECK(priority IN (1, 2, 3)),
    status TEXT NOT NULL DEFAULT 'TODO' CHECK(status IN ('TODO', 'DONE')),
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT,
    completed_at TEXT
);
```

각 컬럼의 역할은 다음과 같습니다.

| id           | 할 일 고유 번호 |
| title        | 할 일 제목      |
| description  | 상세 설명       |
| due_date     | 마감일         |
| priority     | 우선순위        |
| status       | 완료 여부       |
| created_at   | 생성 시간       |
| updated_at   | 수정 시간       |
| completed_at | 완료 시간       |

## 실행 방법
### 1. 가상환경 생성
python -m venv .venv

### 2. 가상환경 실행
.venv\Scripts\activate

### 3. 패키지 설치
pip install flask

### 4. 서버 실행
python app.py

### 5. 브라우저 접속
http://127.0.0.1:5000

## 코드 특징

이 프로젝트는 역할을 나누어 구성했습니다.

* `app.py`는 Flask 서버와 API를 담당합니다.
* `database.py`는 SQLite 연결을 담당합니다.
* `models.py`는 Todo 데이터를 객체로 변환하는 역할을 합니다.
* `repository.py`는 SQL 실행과 데이터베이스 접근을 담당합니다.
* `todo.js`는 화면 동작과 서버 API 요청을 담당합니다.

특히 `TodoRepository` 클래스를 사용해 데이터베이스 관련 코드를 분리했습니다.
이를 통해 SQL 실행 부분을 한 곳에서 관리할 수 있고, 코드 수정과 유지보수가 쉬워지도록 구성했습니다.

## 구현하며 배운 점
이 프로젝트를 통해 Flask를 이용한 웹 서버 구성, SQLite 데이터베이스 사용, JavaScript Fetch API를 통한 비동기 통신 방식을 학습할 수 있었습니다.
또한 CRUD 기능을 구현하면서 웹 애플리케이션의 기본 동작 흐름을 이해할 수 있었습니다.

## 향후 개선 방향
추후에는 로그인 기능, 사용자별 할 일 관리, 카테고리 기능, 캘린더 화면, 완료율 통계 기능 등을 추가하여 더 완성도 높은 서비스로 확장할 수 있습니다.
