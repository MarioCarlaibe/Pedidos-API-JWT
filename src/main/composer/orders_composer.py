from src.controllers.login_creator import LoginCreator
from src.controllers.orders import OrderCreator, OrderLister
from src.controllers.user_register import UserRegister
from src.drivers.jwt_handler import JwtHandler
from src.drivers.password_handler import PasswordHandler
from src.models.repositories.order_repository import OrderRepository
from src.models.repositories.user_repository import UserRepository
from src.models.settings.db_connection_handler import DbConnectionHandler
from src.views.orders_view import OrderCreatorView, OrderListerView
from src.views.users_view import LoginCreatorView, UserRegisterView


def orders_composer(database: DbConnectionHandler, jwt_handler: JwtHandler) -> dict:
    users = UserRepository(database)
    orders = OrderRepository(database)
    passwords = PasswordHandler()
    return {
        "register": UserRegisterView(UserRegister(users, passwords)),
        "login": LoginCreatorView(LoginCreator(users, passwords, jwt_handler)),
        "create_order": OrderCreatorView(OrderCreator(orders)),
        "list_orders": OrderListerView(OrderLister(orders)),
    }
