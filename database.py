import sqlite3
from contextlib import contextmanager
from typing import Iterator

from config import DB_PATH, SCHEMA_PATH


class Database:
    """
    SQLite 데이터베이스 연결과 초기화를 담당하는 클래스
    """

    def __init__(self, db_path=DB_PATH, schema_path=SCHEMA_PATH):
        self.db_path = db_path
        self.schema_path = schema_path

    def connect(self) -> sqlite3.Connection:
        """
        SQLite 연결 객체를 생성
        조회 결과를 컬럼명으로 접근할 수 있도록 row_factory를 설정
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self) -> None:
        """
        schema.sql 파일을 실행하여 테이블과 인덱스를 생성
        """
        if not self.schema_path.exists():
            raise FileNotFoundError("schema.sql 파일을 찾을 수 없습니다.")

        with self.connect() as conn:
            with open(self.schema_path, "r", encoding="utf-8") as file:
                conn.executescript(file.read())
            conn.commit()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """
        INSERT, UPDATE, DELETE 작업을 안전하게 처리하기 위한 트랜잭션
        오류가 발생하면 rollback 처리
        """
        conn = self.connect()

        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()