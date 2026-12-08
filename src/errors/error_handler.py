from src.errors.types import HttpError
from src.views.http_types import HttpResponse


def handle_errors(error: Exception) -> HttpResponse:
    if isinstance(error, HttpError):
        return HttpResponse({"errors": [{"title": error.title, "detail": str(error)}]}, error.status_code)

    return HttpResponse(
        {"errors": [{"title": "Server Error", "detail": "Erro interno."}]},
        500,
    )
