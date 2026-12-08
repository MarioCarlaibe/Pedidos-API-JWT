from datetime import UTC, datetime, timedelta

import jwt

ALGORITHM = "HS256"
ISSUER = "pedidos-api"
TOKEN_DURATION = timedelta(hours=1)


class JwtHandler:
    def __init__(self, key: str) -> None:
        self.__key = key

    def create_jwt_token(self, user_id: int, username: str) -> str:
        now = datetime.now(UTC)
        return jwt.encode(
            {"sub": str(user_id), "username": username, "iat": now,
             "exp": now + TOKEN_DURATION, "iss": ISSUER},
            self.__key,
            algorithm=ALGORITHM,
        )

    def decode_jwt_token(self, token: str) -> dict:
        return jwt.decode(
            token,
            self.__key,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            options={"require": ["sub", "username", "iat", "exp", "iss"]},
        )
