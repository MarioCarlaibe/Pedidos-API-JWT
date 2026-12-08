from dataclasses import dataclass


@dataclass
class HttpRequest:
    body: object = None
    user_id: int | None = None


@dataclass
class HttpResponse:
    body: dict
    status_code: int
