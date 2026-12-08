from src.models.repositories.order_repository import OrderRepository


class OrderCreator:
    def __init__(self, repository: OrderRepository) -> None:
        self.__repository = repository

    def create(self, user_id: int, description: str) -> dict:
        return self.__repository.create_order(user_id, description)


class OrderLister:
    def __init__(self, repository: OrderRepository) -> None:
        self.__repository = repository

    def list(self, user_id: int) -> list[dict]:
        return self.__repository.list_orders(user_id)
