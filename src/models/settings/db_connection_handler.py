import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = PROJECT_ROOT / "storage.db"
SCHEMA_PATH = PROJECT_ROOT / "init" / "schema.sql"


class DbConnectionHandler:
    def __init__(self, path: str | Path) -> None:
        self.__path = Path(path)

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.__path)) as connection:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            with connection:
                yield connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
