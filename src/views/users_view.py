from src.controllers.login_creator import LoginCreator
from src.controllers.user_register import UserRegister
from src.views.http_types import HttpRequest, HttpResponse
from src.views.validators import read_credentials


class UserRegisterView:
    def __init__(self, controller: UserRegister) -> None:
        self.__controller = controller

    def handle(self, request: HttpRequest) -> HttpResponse:
        username, password = read_credentials(request.body)
        return HttpResponse({"data": self.__controller.registry(username, password)}, 201)


class LoginCreatorView:
    def __init__(self, controller: LoginCreator) -> None:
        self.__controller = controller

    def handle(self, request: HttpRequest) -> HttpResponse:
        username, password = read_credentials(request.body)
        return HttpResponse({"data": self.__controller.create(username, password)}, 200)
