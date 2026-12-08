from flask import Blueprint, jsonify, request

from src.drivers.jwt_handler import JwtHandler
from src.main.middlewares.auth_jwt import auth_jwt_verify
from src.views.http_types import HttpRequest


def orders_routes(views: dict, jwt_handler: JwtHandler) -> Blueprint:
    blueprint = Blueprint("orders", __name__)

    @blueprint.post("/users")
    def register_user():
        response = views["register"].handle(HttpRequest(body=request.get_json(silent=True)))
        return jsonify(response.body), response.status_code

    @blueprint.post("/login")
    def login():
        response = views["login"].handle(HttpRequest(body=request.get_json(silent=True)))
        return jsonify(response.body), response.status_code

    @blueprint.post("/orders")
    def create_order():
        user_id = auth_jwt_verify(request.headers.get("Authorization"), jwt_handler)
        http_request = HttpRequest(body=request.get_json(silent=True), user_id=user_id)
        response = views["create_order"].handle(http_request)
        return jsonify(response.body), response.status_code

    @blueprint.get("/orders")
    def list_orders():
        user_id = auth_jwt_verify(request.headers.get("Authorization"), jwt_handler)
        response = views["list_orders"].handle(HttpRequest(user_id=user_id))
        return jsonify(response.body), response.status_code

    return blueprint
