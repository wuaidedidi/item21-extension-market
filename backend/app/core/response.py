from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def api_response(data: Any = None, message: str = "success", code: int = 200, status_code: int = 200):
    return JSONResponse(status_code=status_code, content=jsonable_encoder({"code": code, "message": message, "data": data}))


class AppError(Exception):
    def __init__(self, message: str, code: int = 400, status_code: int = 200):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)
