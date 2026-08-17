-- TODO 리스트의 데이터 저장할 테이블과 인덱스를 만드는 코드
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

CREATE INDEX IF NOT EXISTS idx_todos_status
ON todos(status);

CREATE INDEX IF NOT EXISTS idx_todos_due_date
ON todos(due_date);

CREATE INDEX IF NOT EXISTS idx_todos_priority
ON todos(priority);