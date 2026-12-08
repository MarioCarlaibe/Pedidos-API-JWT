import sqlite3
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from src.drivers.jwt_handler import ALGORITHM, ISSUER, JwtHandler
from src.main.server.server import create_app

KEY = "chave-do-ambiente-de-teste-com-32-bytes-ou-mais"
PASSWORD = "senha-exemplo"


@pytest.fixture
def client(tmp_path):
    return create_app(tmp_path / "orders.db", jwt_secret=KEY).test_client()


def register_and_login(client, username):
    credentials = {"username": username, "password": PASSWORD}
    registered = client.post("/users", json=credentials)
    assert registered.status_code == 201
    response = client.post("/login", json=credentials)
    assert response.status_code == 200
    return response.json["data"]


def bearer(login):
    return {"Authorization": f"Bearer {login['token']}"}


def test_login_has_claims_and_database_stores_hash(tmp_path):
    database_path = tmp_path / "orders.db"
    client = create_app(database_path, jwt_secret=KEY).test_client()
    login = register_and_login(client, "ana")
    claims = JwtHandler(KEY).decode_jwt_token(login["token"])

    assert claims["sub"] == str(login["user_id"])
    assert claims["username"] == login["username"] == "ana"
    assert claims["exp"] - claims["iat"] == 3600
    with sqlite3.connect(database_path) as database:
        password_hash = database.execute("SELECT password_hash FROM users").fetchone()[0]
    assert password_hash.startswith("$2b$") and PASSWORD not in password_hash
    assert set(login) == {"user_id", "username", "token"}


def test_orders_are_isolated_for_each_user(client):
    ana = register_and_login(client, "ana")
    bruno = register_and_login(client, "bruno")
    first = client.post("/orders", json={"description": "Caderno"}, headers=bearer(ana))
    second = client.post("/orders", json={"description": "Livro"}, headers=bearer(bruno))
    assert first.status_code == second.status_code == 201
    first_order, second_order = first.json["data"], second.json["data"]
    assert first_order["user_id"] == ana["user_id"]
    assert second_order["user_id"] == bruno["user_id"]
    assert first_order["created_at"].endswith("Z")

    other_id = bruno["user_id"]
    assert client.get(f"/orders?user_id={other_id}", headers={**bearer(ana), "uid": str(other_id)}).json == {
        "data": [first_order]
    }
    assert client.get("/orders", headers=bearer(bruno)).json == {"data": [second_order]}
    response = client.post("/orders", json={"description": "Outro pedido", "user_id": other_id}, headers=bearer(ana))
    assert response.status_code == 400
    assert client.get("/orders", headers=bearer(bruno)).json == {"data": [second_order]}


@pytest.mark.parametrize("method", ["GET", "POST"])
@pytest.mark.parametrize("authorization", [None, "Bearer", "Basic exemplo", "Bearer token-invalido"])
def test_protected_routes_require_valid_token(client, method, authorization):
    headers = {"Authorization": authorization} if authorization is not None else {}
    response = client.open("/orders", method=method, headers=headers)
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_rejects_expired_token(client):
    now = datetime.now(UTC)
    token = jwt.encode(
        {"sub": "1", "username": "ana", "iss": ISSUER,
         "iat": now - timedelta(hours=2), "exp": now - timedelta(hours=1)},
        KEY,
        algorithm=ALGORITHM,
    )
    response = client.get("/orders", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_duplicate_user_and_wrong_password(client):
    register_and_login(client, "ana")
    assert client.post("/users", json={"username": "ana", "password": PASSWORD}).status_code == 409
    wrong = client.post("/login", json={"username": "ana", "password": "senha-errada"})
    unknown = client.post("/login", json={"username": "maria", "password": "senha-errada"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json == unknown.json


@pytest.mark.parametrize("body", [[], {}, {"username": "ana", "password": "á" * 37}])
def test_register_validates_input(client, body):
    assert client.post("/users", json=body).status_code == 400


def test_order_validates_json_and_description_before_saving(client):
    login = register_and_login(client, "ana")
    headers = bearer(login)
    assert client.post("/orders", headers=headers, data="{", content_type="application/json").status_code == 400
    assert client.post("/orders", headers=headers, json={"description": "  "}).status_code == 400
    assert client.post("/orders", headers=headers, json={"description": "x" * 501}).status_code == 400
    assert client.get("/orders", headers=headers).json == {"data": []}


def test_orders_persist_after_reopening_database(tmp_path):
    database_path = tmp_path / "orders.db"
    first = create_app(database_path, jwt_secret=KEY).test_client()
    login = register_and_login(first, "ana")
    assert first.post("/orders", json={"description": "Caderno"}, headers=bearer(login)).status_code == 201

    second = create_app(database_path, jwt_secret=KEY).test_client()
    result = second.get("/orders", headers=bearer(login))
    assert result.json["data"][0]["description"] == "Caderno"
