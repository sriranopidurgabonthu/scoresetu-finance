import sqlite3
from pathlib import Path

from app.config import DATA_DIR, DB_PATH


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Return a SQLite connection with row factory enabled."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    """Create database tables if they do not exist."""
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                persona_type TEXT NOT NULL,
                is_demo INTEGER NOT NULL DEFAULT 0,
                masked_account TEXT NOT NULL,
                occupation TEXT NOT NULL,
                gender TEXT NOT NULL,
                region TEXT NOT NULL,
                summary TEXT NOT NULL DEFAULT '',
                repayment_label INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                direction TEXT NOT NULL CHECK(direction IN ('credit', 'debit')),
                category TEXT NOT NULL,
                counterparty_type TEXT NOT NULL,
                running_balance REAL NOT NULL,
                due_date TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );

            CREATE INDEX IF NOT EXISTS idx_txn_user_date
                ON transactions(user_id, date);

            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                user_ref TEXT NOT NULL,
                source_type TEXT NOT NULL,
                consent_granted INTEGER NOT NULL,
                model_version TEXT NOT NULL,
                features_json TEXT NOT NULL,
                score INTEGER NOT NULL,
                risk_band TEXT NOT NULL,
                confidence TEXT NOT NULL,
                top_factors_json TEXT NOT NULL
            );
            """
        )
        conn.commit()
    finally:
        conn.close()
