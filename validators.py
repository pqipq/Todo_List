from datetime import datetime
from typing import Optional, Union

from config import DATE_FORMAT, MAX_DESCRIPTION_LENGTH, MAX_TITLE_LENGTH
from models import Priority


class ValidationError(ValueError):
    """
    사용자 입력값이 올바르지 않을 때 발생하는 예외입니다.
    """

    pass


def validate_title(title: str) -> str:
    title = title.strip()

    if not title:
        raise ValidationError("제목은 반드시 입력해야 합니다.")

    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError(f"제목은 {MAX_TITLE_LENGTH}자 이하로 입력해야 합니다.")

    return title


def validate_description(description: Optional[str]) -> Optional[str]:
    if description is None:
        return None

    description = description.strip()

    if not description:
        return None

    if len(description) > MAX_DESCRIPTION_LENGTH:
        raise ValidationError(f"설명은 {MAX_DESCRIPTION_LENGTH}자 이하로 입력해야 합니다.")

    return description


def validate_due_date(due_date: Optional[str]) -> Optional[str]:
    if due_date is None:
        return None

    due_date = due_date.strip()

    if not due_date:
        return None

    try:
        datetime.strptime(due_date, DATE_FORMAT)
    except ValueError as exc:
        raise ValidationError("마감일은 YYYY-MM-DD 형식으로 입력해야 합니다.") from exc

    return due_date


def parse_priority(value: Optional[Union[str, int]]) -> Priority:
    if value is None:
        return Priority.NORMAL

    value = str(value).strip().lower()

    if value in ("1", "높음", "high"):
        return Priority.HIGH

    if value in ("2", "보통", "normal", ""):
        return Priority.NORMAL

    if value in ("3", "낮음", "low"):
        return Priority.LOW

    raise ValidationError("중요도는 1, 2, 3 중 하나로 입력해야 합니다.")