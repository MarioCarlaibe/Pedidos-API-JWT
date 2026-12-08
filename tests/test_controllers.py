from unittest.mock import Mock

import pytest

from src.controllers.login_creator import LoginCreator
from src.controllers.orders import OrderCreator, OrderLister
from src.controllers.user_register import UserRegister
from src.drivers.jwt_handler import JwtHandler
from src.drivers.password_handler import PasswordHandler
from src.errors.types import HttpConflictError, HttpUnauthorizedError
from src.models.repositories.order_repository import OrderRepository
from src.models.repositories.user_repository import UserRepository


def test_register_passes_hash_to_repository():
    repository = Mock(spec=UserRepository)
    passwords = Mock(spec=PasswordHandler)
    repository.registry_user.return_value = 8
    passwords.hash_password.return_value = "hash-de-teste"

    result = UserRegister(repository, passwords).registry("ana", "senha-exemplo")

    repository.registry_user.assert_called_once_with("ana", "hash-de-teste")
    assert result == {"id": 8, "username": "ana"}


def test_register_returns_conflict_for_duplicate_username():
    repository = Mock(spec=UserRepository)
    repository.registry_user.return_value = None
    passwords = Mock(spec=PasswordHandler)

    with pytest.raises(HttpConflictError):
        UserRegister(repository, passwords).registry("ana", "senha-exemplo")


def test_login_uses_identity_from_database():
    repository = Mock(spec=UserRepository)
    repository.get_user_by_username.return_value = {"id": 8, "username": "ana", "password_hash": "hash"}
    passwords = Mock(spec=PasswordHandler)
    passwords.check_password.return_value = True
    tokens = Mock(spec=JwtHandler)
    tokens.create_jwt_token.return_value = "token-de-teste"

    result = LoginCreator(repository, passwords, tokens).create("ana", "senha-exemplo")

    passwords.check_password.assert_called_once_with("senha-exemplo", "hash")
    tokens.create_jwt_token.assert_called_once_with(8, "ana")
    assert result == {"user_id": 8, "username": "ana", "token": "token-de-teste"}


@pytest.mark.parametrize("user", [None, {"id": 8, "username": "ana", "password_hash": "hash"}])
def test_login_does_not_issue_token_with_invalid_credentials(user):
    repository = Mock(spec=UserRepository)
    repository.get_user_by_username.return_value = user
    passwords = Mock(spec=PasswordHandler)
    passwords.check_password.return_value = False
    tokens = Mock(spec=JwtHandler)

    with pytest.raises(HttpUnauthorizedError, match="Credenciais inválidas"):
        LoginCreator(repository, passwords, tokens).create("ana", "senha-errada")

    tokens.create_jwt_token.assert_not_called()


def test_order_creator_passes_owner_to_repository():
    repository = Mock(spec=OrderRepository)
    repository.create_order.return_value = {"id": 1, "user_id": 8, "description": "Caderno"}
    result = OrderCreator(repository).create(8, "Caderno")

    repository.create_order.assert_called_once_with(8, "Caderno")
    assert result["user_id"] == 8


def test_order_lister_passes_owner_to_repository():
    repository = Mock(spec=OrderRepository)
    repository.list_orders.return_value = []
    assert OrderLister(repository).list(8) == []
    repository.list_orders.assert_called_once_with(8)
