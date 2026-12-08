import jwt

from src.drivers.jwt_handler import JwtHandler
from src.errors.types import HttpUnauthorizedError


def auth_jwt_verify(authorization: str | None, jwt_handler: JwtHandler) -> int:
    parts = (authorization or "").split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HttpUnauthorizedError("Envie um token no cabeçalho Authorization: Bearer.")

    try:
        claims = jwt_handler.decode_jwt_token(parts[1])
    except jwt.InvalidTokenError as error:
        raise HttpUnauthorizedError("Token inválido ou expirado.") from error

    subject = claims["sub"]
    if not isinstance(subject, str) or not subject.isascii() or not subject.isdecimal() or len(subject) > 19:
        raise HttpUnauthorizedError("Identidade do token inválida.")
    user_id = int(subject)
    if not 1 <= user_id <= 2**63 - 1:
        raise HttpUnauthorizedError("Identidade do token inválida.")
    return user_id
