from src.controllers.orders import OrderCreator, OrderLister
from src.views.http_types import HttpRequest, HttpResponse
from src.views.validators import read_description


class OrderCreatorView:
    def __init__(self, controller: OrderCreator) -> None:
        self.__controller = controller

    def handle(self, request: HttpRequest) -> HttpResponse:
        description = read_description(request.body)
        return HttpResponse({"data": self.__controller.create(request.user_id, description)}, 201)


class OrderListerView:
    def __init__(self, controller: OrderLister) -> None:
        self.__controller = controller

    def handle(self, request: HttpRequest) -> HttpResponse:
        return HttpResponse({"data": self.__controller.list(request.user_id)}, 200)
