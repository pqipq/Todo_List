import webbrowser
from threading import Timer

from flask import Flask, render_template, request, jsonify

from database import Database
from todo_repository import TodoRepository
from todo_service import TodoService
from validators import ValidationError


app = Flask(__name__)
app.secret_key = "todo-list-secret-key"

database = Database()
database.initialize()

repository = TodoRepository(database)
todo_service = TodoService(repository)

# 딕셔너리 구조로 정보 반환
def todo_to_dict(todo):
    return {
        "id": todo.id,
        "title": todo.title,
        "description": todo.description or "",
        "description_label": todo.description_label,
        "due_date": todo.due_date or "",
        "due_date_label": todo.due_date_label,
        "priority": int(todo.priority),
        "priority_label": todo.priority_label,
        "status": todo.status.value,
        "status_label": todo.status_label,
        "is_done": todo.is_done,
        "is_overdue": todo.is_overdue,
        "created_at": todo.created_at,
        "updated_at": todo.updated_at or "-",
        "completed_at": todo.completed_at or "-",
    }


def success_response(data=None, message=None, status_code=200):
    response = {
        "success": True,
        "data": data,
        "message": message,
    }
    return jsonify(response), status_code


def error_response(message, status_code=400):
    response = {
        "success": False,
        "message": message,
    }
    return jsonify(response), status_code


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/todos", methods=["GET"])
def get_todos():
    view = request.args.get("view", "all")
    keyword = request.args.get("keyword", "").strip()

    try:
        if keyword:
            todos = todo_service.search_todos(keyword)
            title = f"검색 결과: {keyword}"
        elif view == "todo":
            todos = todo_service.get_incomplete_todos()
            title = "미완료 할 일"
        elif view == "done":
            todos = todo_service.get_completed_todos()
            title = "완료한 할 일"
        elif view == "overdue":
            todos = todo_service.get_overdue_todos()
            title = "마감일 지난 할 일"
        else:
            todos = todo_service.get_all_todos()
            title = "전체 할 일"

        data = {
            "title": title,
            "todos": [todo_to_dict(todo) for todo in todos],
        }

        return success_response(data=data)

    except ValidationError as error:
        return error_response(str(error))


@app.route("/api/todos/<int:todo_id>", methods=["GET"])
def get_todo(todo_id):
    try:
        todo = todo_service.get_todo(todo_id)
        return success_response(data=todo_to_dict(todo))
    except ValidationError as error:
        return error_response(str(error), 404)


@app.route("/api/todos", methods=["POST"])
def create_todo():
    data = request.get_json() or {}

    try:
        todo_id = todo_service.add_todo(
            title=data.get("title", ""),
            description=data.get("description", ""),
            due_date=data.get("due_date", ""),
            priority=data.get("priority", "2"),
        )

        return success_response(
            data={"id": todo_id},
            message="할 일이 추가되었습니다.",
            status_code=201,
        )

    except ValidationError as error:
        return error_response(str(error))


@app.route("/api/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    data = request.get_json() or {}

    changes = {
        "title": data.get("title", ""),
        "description": data.get("description", ""),
        "due_date": data.get("due_date", ""),
        "priority": data.get("priority", "2"),
    }

    try:
        todo_service.update_todo(todo_id, changes)
        return success_response(message="할 일이 수정되었습니다.")
    except ValidationError as error:
        return error_response(str(error))


@app.route("/api/todos/<int:todo_id>/complete", methods=["PATCH"])
def complete_todo(todo_id):
    try:
        todo_service.complete_todo(todo_id)
        return success_response(message="할 일이 완료 처리되었습니다.")
    except ValidationError as error:
        return error_response(str(error))


@app.route("/api/todos/<int:todo_id>/reopen", methods=["PATCH"])
def reopen_todo(todo_id):
    try:
        todo_service.reopen_todo(todo_id)
        return success_response(message="완료가 취소되었습니다.")
    except ValidationError as error:
        return error_response(str(error))


@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    try:
        todo_service.delete_todo(todo_id)
        return success_response(message="할 일이 삭제되었습니다.")
    except ValidationError as error:
        return error_response(str(error))


def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")


if __name__ == "__main__":
    Timer(1.0, open_browser).start()
    app.run(debug=True, use_reloader=False)