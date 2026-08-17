from dataclasses import dataclass
from datetime import date
from enum import Enum, IntEnum
from typing import Optional
from sqlite3 import Row


class Priority(IntEnum):
    HIGH = 1
    NORMAL = 2
    LOW = 3

    @property
    def label(self) -> str:
        if self == Priority.HIGH:
            return "높음"
        if self == Priority.NORMAL:
            return "보통"
        return "낮음"


class TodoStatus(str, Enum):
    TODO = "TODO"
    DONE = "DONE"

    @property
    def label(self) -> str:
        if self == TodoStatus.DONE:
            return "완료"
        return "미완료"


@dataclass(frozen=True)
class Todo:
    id: int
    title: str
    description: Optional[str]
    due_date: Optional[str]
    priority: Priority
    status: TodoStatus
    created_at: str
    updated_at: Optional[str]
    completed_at: Optional[str]

    @classmethod
    def from_row(cls, row: Row) -> "Todo":
        return cls(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            due_date=row["due_date"],
            priority=Priority(row["priority"]),
            status=TodoStatus(row["status"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            completed_at=row["completed_at"],
        )

    @property
    def is_done(self) -> bool:
        return self.status == TodoStatus.DONE

    @property
    def is_overdue(self) -> bool:
        if self.is_done:
            return False

        if not self.due_date:
            return False

        return self.due_date < date.today().isoformat()

    @property
    def status_label(self) -> str:
        return self.status.label

    @property
    def priority_label(self) -> str:
        return self.priority.label

    @property
    def description_label(self) -> str:
        return self.description if self.description else "없음"

    @property
    def due_date_label(self) -> str:
        return self.due_date if self.due_date else "없음"