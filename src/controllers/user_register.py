from src.drivers.password_handler import PasswordHandler
from src.errors.types import HttpConflictError
from src.models.repositories.user_repository import UserRepository


class UserRegister:
    def __init__(self, repository: UserRepository, password_handler: PasswordHandler) -> None:
        self.__repository = repository
        self.__password_handler = password_handler

    def registry(self, username: str, password: str) -> dict:
        password_hash = self.__password_handler.hash_password(password)
        user_id = self.__repository.registry_user(username, password_hash)
        if user_id is None:
            raise HttpConflictError("Nome de usuário já cadastrado.")
        return {"id": user_id, "username": username}
