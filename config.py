from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "todo.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

DATE_FORMAT = "%Y-%m-%d"

MAX_TITLE_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 500