from src.drivers.jwt_handler import JwtHandler
from src.drivers.password_handler import PasswordHandler
from src.errors.types import HttpUnauthorizedError
from src.models.repositories.user_repository import UserRepository


class LoginCreator:
    def __init__(self, repository: UserRepository, password_handler: PasswordHandler, jwt_handler: JwtHandler) -> None:
        self.__repository = repository
        self.__password_handler = password_handler
        self.__jwt_handler = jwt_handler

    def create(self, username: str, password: str) -> dict:
        user = self.__repository.get_user_by_username(username)
        if user is None or not self.__password_handler.check_password(password, user["password_hash"]):
            raise HttpUnauthorizedError("Credenciais inválidas.")

        token = self.__jwt_handler.create_jwt_token(user["id"], user["username"])
        return {"user_id": user["id"], "username": user["username"], "token": token}
