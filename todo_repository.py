from typing import Any, Dict, List, Optional

from database import Database
from models import Todo


class TodoRepository:
    """
    TodoRepository는 todos 테이블과 직접 연결되는 클래스입니다.

    역할:
    - 할 일 추가
    - 할 일 전체 조회
    - 상태별 조회
    - 검색
    - 수정
    - 완료 처리
    - 다시 열기
    - 삭제
    """

    def __init__(self, database: Database):
        self.database = database

    # 여러 개의 Todo 데이터를 조회하는 공통 조회 함수
    def _find_many(self, query: str, params: tuple = ()) -> List[Todo]:
        conn = self.database.connect()

        try:
            rows = conn.execute(query, params).fetchall()
            return [Todo.from_row(row) for row in rows]
        finally:
            conn.close()

    # 하나의 Todo 데이터를 조회하는 공통 조회 함수
    def _find_one(self, query: str, params: tuple = ()) -> Optional[Todo]:
        conn = self.database.connect()

        try:
            row = conn.execute(query, params).fetchone()

            if row is None:
                return None

            return Todo.from_row(row)
        finally:
            conn.close()

    # 할 일 추가
    def create(
        self,
        title: str,
        description: Optional[str],
        due_date: Optional[str],
        priority: int,
    ) -> int:
        """
        새로운 할 일을 추가하고, 추가된 할 일의 id를 반환합니다.
        """
        with self.database.transaction() as conn:
            cursor = conn.execute(
                """
                INSERT INTO todos (title, description, due_date, priority)
                VALUES (?, ?, ?, ?)
                """,
                (title, description, due_date, priority),
            )

            return int(cursor.lastrowid)

    # 전체 조회
    def find_all(self) -> List[Todo]:
        """
        정렬 기준:
        1. 아직 완료하지 않은 할 일 먼저
        2. 우선순위 높은 것 먼저
        3. 마감일 있는 것 먼저
        4. 마감일 빠른 것 먼저
        5. 최근 등록한 것 먼저
        """
        query = """
            SELECT *
            FROM todos
            ORDER BY
                CASE status
                    WHEN 'TODO' THEN 1
                    WHEN 'DONE' THEN 2
                END ASC,
                priority ASC,
                CASE
                    WHEN due_date IS NULL OR due_date = '' THEN 1
                    ELSE 0
                END ASC,
                due_date ASC,
                id DESC
        """

        return self._find_many(query)

    # 상태별 조회
    def find_by_status(self, status: str) -> List[Todo]:
        """
        TODO 또는 DONE 상태에 해당하는 할 일만 조회\
        """
        query = """
            SELECT *
            FROM todos
            WHERE status = ?
            ORDER BY priority ASC, due_date ASC, id DESC
        """

        return self._find_many(query, (status,))

    # id로 하나 조회
    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        query = """
            SELECT *
            FROM todos
            WHERE id = ?
        """

        return self._find_one(query, (todo_id,))

    # 제목 또는 설명에 검색어가 포함된 할 일을 조회
    def search(self, keyword: str) -> List[Todo]:
        search_keyword = f"%{keyword}%"

        query = """
            SELECT *
            FROM todos
            WHERE title LIKE ?
               OR COALESCE(description, '') LIKE ?
            ORDER BY id DESC
        """

        return self._find_many(query, (search_keyword, search_keyword))

    # 할 일 수정
    def update(self, todo_id: int, changes: Dict[str, Any]) -> bool:
        if not changes:
            return False

        allowed_columns = {
            "title",
            "description",
            "due_date",
            "priority",
            "status",
            "completed_at",
        }

        columns = []
        values = []

        for column, value in changes.items():
            if column in allowed_columns:
                columns.append(f"{column} = ?")
                values.append(value)

        if not columns:
            return False

        set_clause = ", ".join(columns)

        query = f"""
            UPDATE todos
            SET {set_clause},
                updated_at = datetime('now', 'localtime')
            WHERE id = ?
        """

        values.append(todo_id)

        with self.database.transaction() as conn:
            cursor = conn.execute(query, values)
            return cursor.rowcount > 0

    # 완료 처리
    def mark_done(self, todo_id: int) -> bool:
        with self.database.transaction() as conn:
            cursor = conn.execute(
                """
                UPDATE todos
                SET status = 'DONE',
                    completed_at = datetime('now', 'localtime'),
                    updated_at = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (todo_id,),
            )

            return cursor.rowcount > 0

    # 완료된 일을 다시 TODO 상태로 변경
    def reopen(self, todo_id: int) -> bool:
        with self.database.transaction() as conn:
            cursor = conn.execute(
                """
                UPDATE todos
                SET status = 'TODO',
                    completed_at = NULL,
                    updated_at = datetime('now', 'localtime')
                WHERE id = ?
                """,
                (todo_id,),
            )

            return cursor.rowcount > 0

    # 삭제
    def delete(self, todo_id: int) -> bool:
        with self.database.transaction() as conn:
            cursor = conn.execute(
                """
                DELETE FROM todos
                WHERE id = ?
                """,
                (todo_id,),
            )

            return cursor.rowcount > 0

    # 마감일 지난 할 일 조회
    def find_overdue(self, today: str) -> List[Todo]:
        query = """
            SELECT *
            FROM todos
            WHERE status = 'TODO'
              AND due_date IS NOT NULL
              AND due_date < ?
            ORDER BY due_date ASC, priority ASC, id DESC
        """

        return self._find_many(query, (today,))