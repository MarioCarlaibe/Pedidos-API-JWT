import os
from pathlib import Path
from secrets import token_hex

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from src.drivers.jwt_handler import JwtHandler
from src.errors.error_handler import handle_errors
from src.errors.types import HttpError, HttpUnauthorizedError
from src.main.composer.orders_composer import orders_composer
from src.main.routes.orders_routes import orders_routes
from src.models.settings.db_connection_handler import DEFAULT_DB, DbConnectionHandler


def create_app(database_path: str | Path | None = None, jwt_secret: str | None = None) -> Flask:
    key = jwt_secret if jwt_secret is not None else os.getenv("JWT_SECRET", token_hex(32))
    if len(key.strip().encode("utf-8")) < 32:
        raise ValueError("JWT_SECRET deve ter pelo menos 32 bytes.")

    database = DbConnectionHandler(database_path or os.getenv("DATABASE_PATH") or DEFAULT_DB)
    database.initialize()
    jwt_handler = JwtHandler(key)

    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    app.register_blueprint(orders_routes(orders_composer(database, jwt_handler), jwt_handler))

    @app.errorhandler(HttpError)
    def handle_known_error(error):
        result = handle_errors(error)
        response = jsonify(result.body)
        response.status_code = result.status_code
        if isinstance(error, HttpUnauthorizedError):
            response.headers["WWW-Authenticate"] = "Bearer"
        return response

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        response = error.get_response()
        response.set_data(app.json.dumps({"errors": [{"title": error.name, "detail": error.description}]}))
        response.content_type = "application/json"
        return response

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Erro inesperado ao processar a requisição")
        result = handle_errors(error)
        return jsonify(result.body), result.status_code

    return app
