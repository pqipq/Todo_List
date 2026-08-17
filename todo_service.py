from datetime import date
from typing import Any, Dict, List, Optional, Union

from models import Todo
from todo_repository import TodoRepository
from validators import (
    ValidationError,
    parse_priority,
    validate_description,
    validate_due_date,
    validate_title,
)


class TodoService:
    """
    TODO 기능의 비즈니스 로직을 담당
    사용자 입력값 검증 후 Repository를 호출
    """

    def __init__(self, repository: TodoRepository):
        self.repository = repository

    def add_todo(
        self,
        title: str,
        description: Optional[str],
        due_date: Optional[str],
        priority: Optional[Union[str, int]],
    ) -> int:
        validated_title = validate_title(title)
        validated_description = validate_description(description)
        validated_due_date = validate_due_date(due_date)
        parsed_priority = parse_priority(priority)

        return self.repository.create(
            title=validated_title,
            description=validated_description,
            due_date=validated_due_date,
            priority=int(parsed_priority),
        )

    def get_all_todos(self) -> List[Todo]:
        return self.repository.find_all()

    def get_incomplete_todos(self) -> List[Todo]:
        return self.repository.find_by_status("TODO")

    def get_completed_todos(self) -> List[Todo]:
        return self.repository.find_by_status("DONE")

    def get_todo(self, todo_id: int) -> Todo:
        todo = self.repository.find_by_id(todo_id)

        if todo is None:
            raise ValidationError("해당 ID의 할 일이 존재하지 않습니다.")

        return todo

    def search_todos(self, keyword: str) -> List[Todo]:
        keyword = keyword.strip()

        if not keyword:
            raise ValidationError("검색어를 입력해야 합니다.")

        return self.repository.search(keyword)

    def update_todo(self, todo_id: int, changes: Dict[str, Any]) -> bool:
        self.get_todo(todo_id)

        validated_changes: Dict[str, Any] = {}

        if "title" in changes:
            validated_changes["title"] = validate_title(changes["title"])

        if "description" in changes:
            validated_changes["description"] = validate_description(changes["description"])

        if "due_date" in changes:
            validated_changes["due_date"] = validate_due_date(changes["due_date"])

        if "priority" in changes:
            validated_changes["priority"] = int(parse_priority(changes["priority"]))

        if not validated_changes:
            return False

        return self.repository.update(todo_id, validated_changes)

    def complete_todo(self, todo_id: int) -> bool:
        todo = self.get_todo(todo_id)

        if todo.is_done:
            raise ValidationError("이미 완료된 할 일입니다.")

        return self.repository.mark_done(todo_id)

    def reopen_todo(self, todo_id: int) -> bool:
        todo = self.get_todo(todo_id)

        if not todo.is_done:
            raise ValidationError("아직 완료되지 않은 할 일입니다.")

        return self.repository.reopen(todo_id)

    def delete_todo(self, todo_id: int) -> bool:
        self.get_todo(todo_id)
        return self.repository.delete(todo_id)

    def get_overdue_todos(self) -> List[Todo]:
        today = date.today().isoformat()
        return self.repository.find_overdue(today)