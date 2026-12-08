from src.models.settings.db_connection_handler import DbConnectionHandler


class UserRepository:
    def __init__(self, database: DbConnectionHandler) -> None:
        self.__database = database

    def registry_user(self, username: str, password_hash: str) -> int | None:
        with self.__database.connect() as connection:
            user = connection.execute(
                """INSERT INTO users (username, password_hash) VALUES (?, ?)
                ON CONFLICT(username) DO NOTHING RETURNING id""",
                (username, password_hash),
            ).fetchone()
        return user["id"] if user is not None else None

    def get_user_by_username(self, username: str) -> dict | None:
        with self.__database.connect() as connection:
            user = connection.execute(
                "SELECT id, username, password_hash FROM users WHERE username = ?",
                (username,),
            ).fetchone()
        return dict(user) if user is not None else None
