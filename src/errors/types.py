class HttpError(Exception):
    status_code = 500
    title = "Server Error"


class HttpBadRequestError(HttpError):
    status_code = 400
    title = "BadRequest"


class HttpUnauthorizedError(HttpError):
    status_code = 401
    title = "Unauthorized"


class HttpConflictError(HttpError):
    status_code = 409
    title = "Conflict"
