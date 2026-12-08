from src.models.settings.db_connection_handler import DbConnectionHandler


class OrderRepository:
    def __init__(self, database: DbConnectionHandler) -> None:
        self.__database = database

    def create_order(self, user_id: int, description: str) -> dict:
        with self.__database.connect() as connection:
            order = connection.execute(
                """INSERT INTO orders (user_id, description) VALUES (?, ?)
                RETURNING id, user_id, description, created_at""",
                (user_id, description),
            ).fetchone()
        return dict(order)

    def list_orders(self, user_id: int) -> list[dict]:
        with self.__database.connect() as connection:
            orders = connection.execute(
                """SELECT id, user_id, description, created_at
                FROM orders WHERE user_id = ? ORDER BY id DESC""",
                (user_id,),
            ).fetchall()
        return [dict(order) for order in orders]
