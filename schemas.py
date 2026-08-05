from pydantic import BaseModel, HttpUrl
from datetime import datetime

# What the user sends to us
class AuditRequest(BaseModel):
    url: HttpUrl  # This automatically checks if it's a real website URL!

# What we send back to the user (Success)
class AuditResponse(BaseModel):
    request_id: str
    url: str
    status_code: int
    response_time_ms: float
    is_reachable: bool
    cached: bool
    timestamp: str

# What we send back to the user (Error)
class ErrorResponse(BaseModel):
    request_id: str
    error: str
    code: int