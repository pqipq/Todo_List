from database import Database
from models import Todo
from todo_repository import TodoRepository
from todo_service import TodoService
from validators import ValidationError


class TodoApp:
    """
    콘솔 기반 TODO 리스트 애플리케이션
    사용자 입력과 화면 출력을 담당
    """

    def __init__(self):
        database = Database()
        database.initialize()

        repository = TodoRepository(database)
        self.todo_service = TodoService(repository)

    def run(self) -> None:
        while True:
            self.print_menu()
            choice = input("메뉴 선택: ").strip()

            try:
                if choice == "1":
                    self.add_todo_menu()
                elif choice == "2":
                    self.show_todos(self.todo_service.get_all_todos())
                elif choice == "3":
                    self.show_todos(self.todo_service.get_incomplete_todos())
                elif choice == "4":
                    self.show_todos(self.todo_service.get_completed_todos())
                elif choice == "5":
                    self.search_todo_menu()
                elif choice == "6":
                    self.complete_todo_menu()
                elif choice == "7":
                    self.reopen_todo_menu()
                elif choice == "8":
                    self.update_todo_menu()
                elif choice == "9":
                    self.delete_todo_menu()
                elif choice == "10":
                    self.show_todos(self.todo_service.get_overdue_todos())
                elif choice == "0":
                    print("프로그램을 종료합니다.")
                    break
                else:
                    print("올바른 메뉴 번호를 입력해주세요.")

            except ValidationError as error:
                print(f"입력 오류: {error}")

            except Exception as error:
                print(f"예상하지 못한 오류가 발생했습니다: {error}")

    @staticmethod
    def print_menu() -> None:
        print("\n===== TODO 리스트 관리 프로그램 =====")
        print("1. 할 일 추가")
        print("2. 전체 할 일 조회")
        print("3. 미완료 할 일 조회")
        print("4. 완료한 할 일 조회")
        print("5. 할 일 검색")
        print("6. 할 일 완료 처리")
        print("7. 완료 취소")
        print("8. 할 일 수정")
        print("9. 할 일 삭제")
        print("10. 마감일 지난 할 일 조회")
        print("0. 종료")

    @staticmethod
    def input_int(message: str) -> int:
        while True:
            value = input(message).strip()

            try:
                return int(value)
            except ValueError:
                print("숫자를 입력해주세요.")

    @staticmethod
    def input_priority() -> str:
        print("\n중요도를 선택하세요.")
        print("1. 높음")
        print("2. 보통")
        print("3. 낮음")

        value = input("선택, 기본값 2: ").strip()

        if not value:
            return "2"

        return value

    @staticmethod
    def show_todos(todos: list[Todo]) -> None:
        if not todos:
            print("\n조회된 할 일이 없습니다.")
            return

        print("\n===== TODO 목록 =====")

        for todo in todos:
            overdue_mark = " / 마감일 지남" if todo.is_overdue else ""

            print("-" * 60)
            print(f"ID       : {todo.id}")
            print(f"상태     : {todo.status_label}{overdue_mark}")
            print(f"제목     : {todo.title}")
            print(f"설명     : {todo.description_label}")
            print(f"마감일   : {todo.due_date_label}")
            print(f"중요도   : {todo.priority_label}")
            print(f"생성일   : {todo.created_at}")
            print(f"수정일   : {todo.updated_at if todo.updated_at else '-'}")
            print(f"완료일   : {todo.completed_at if todo.completed_at else '-'}")

        print("-" * 60)

    def add_todo_menu(self) -> None:
        print("\n===== 할 일 추가 =====")

        title = input("제목: ")
        description = input("설명, 생략 가능: ")
        due_date = input("마감일 YYYY-MM-DD, 생략 가능: ")
        priority = self.input_priority()

        todo_id = self.todo_service.add_todo(
            title=title,
            description=description,
            due_date=due_date,
            priority=priority,
        )

        print(f"할 일이 추가되었습니다. ID: {todo_id}")

    def search_todo_menu(self) -> None:
        print("\n===== 할 일 검색 =====")

        keyword = input("검색어: ")
        todos = self.todo_service.search_todos(keyword)

        self.show_todos(todos)

    def complete_todo_menu(self) -> None:
        print("\n===== 할 일 완료 처리 =====")

        todo_id = self.input_int("완료 처리할 할 일 ID: ")
        self.todo_service.complete_todo(todo_id)

        print("할 일이 완료 처리되었습니다.")

    def reopen_todo_menu(self) -> None:
        print("\n===== 완료 취소 =====")

        todo_id = self.input_int("완료 취소할 할 일 ID: ")
        self.todo_service.reopen_todo(todo_id)

        print("할 일이 미완료 상태로 변경되었습니다.")

    def update_todo_menu(self) -> None:
        print("\n===== 할 일 수정 =====")

        todo_id = self.input_int("수정할 할 일 ID: ")
        current_todo = self.todo_service.get_todo(todo_id)

        print("\n현재 할 일 정보")
        self.show_todos([current_todo])

        print("\n수정하지 않을 항목은 Enter를 누르세요.")
        print("설명 또는 마감일을 삭제하려면 '-'를 입력하세요.")

        changes = {}

        title = input("새 제목: ").strip()
        if title:
            changes["title"] = title

        description = input("새 설명: ").strip()
        if description == "-":
            changes["description"] = None
        elif description:
            changes["description"] = description

        due_date = input("새 마감일 YYYY-MM-DD: ").strip()
        if due_date == "-":
            changes["due_date"] = None
        elif due_date:
            changes["due_date"] = due_date

        print("\n중요도를 수정하시겠습니까?")
        print("1. 수정")
        print("2. 유지")
        priority_choice = input("선택: ").strip()

        if priority_choice == "1":
            changes["priority"] = self.input_priority()

        updated = self.todo_service.update_todo(todo_id, changes)

        if updated:
            print("할 일이 수정되었습니다.")
        else:
            print("수정된 내용이 없습니다.")

    def delete_todo_menu(self) -> None:
        print("\n===== 할 일 삭제 =====")

        todo_id = self.input_int("삭제할 할 일 ID: ")
        todo = self.todo_service.get_todo(todo_id)

        print("\n삭제할 할 일 정보")
        self.show_todos([todo])

        confirm = input("정말 삭제하시겠습니까? y/n: ").strip().lower()

        if confirm != "y":
            print("삭제를 취소했습니다.")
            return

        self.todo_service.delete_todo(todo_id)

        print("할 일이 삭제되었습니다.")


def main() -> None:
    app = TodoApp()
    app.run()


if __name__ == "__main__":
    main()