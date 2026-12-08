import re

from src.errors.types import HttpBadRequestError


def read_credentials(body: object) -> tuple[str, str]:
    if not isinstance(body, dict) or body.keys() != {"username", "password"}:
        raise HttpBadRequestError("Envie username e password em um objeto JSON.")

    username, password = body["username"], body["password"]
    if not isinstance(username, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]{3,40}", username):
        raise HttpBadRequestError("O username deve ter de 3 a 40 letras, números, pontos, hifens ou sublinhados.")
    if not isinstance(password, str) or len(password) < 8 or not password.strip():
        raise HttpBadRequestError("A senha deve ter pelo menos 8 caracteres.")
    try:
        size = len(password.encode("utf-8"))
    except UnicodeEncodeError as error:
        raise HttpBadRequestError("A senha contém caracteres inválidos.") from error
    if size > 72:
        raise HttpBadRequestError("A senha deve ocupar no máximo 72 bytes em UTF-8.")
    return username, password


def read_description(body: object) -> str:
    if not isinstance(body, dict) or body.keys() != {"description"}:
        raise HttpBadRequestError("Envie apenas o campo description em um objeto JSON.")
    description = body["description"]
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 500:
        raise HttpBadRequestError("A descrição deve ter de 1 a 500 caracteres.")
    try:
        description.encode("utf-8")
    except UnicodeEncodeError as error:
        raise HttpBadRequestError("A descrição contém caracteres inválidos.") from error
    return description.strip()
