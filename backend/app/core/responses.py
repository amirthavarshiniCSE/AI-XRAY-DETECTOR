"""One response shape for the whole API.

Success: {"success": true,  "data": ...}
Failure: {"success": false, "error": {"code": str, "message": str, "details": list}}
"""
from fastapi.responses import JSONResponse

def ok(data=None):
    return {"success": True, "data": data}


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, details: list | None = None):
        super().__init__(message)
        self.status, self.code, self.message, self.details = status, code, message, details or []


def error_response(status: int, code: str, message: str, details: list | None = None):
    headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None
    body = {"success": False, "error": {"code": code, "message": message, "details": details or []}}
    return JSONResponse(body, status_code=status, headers=headers)
