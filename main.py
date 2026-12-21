import base64
import binascii
import os
import secrets
import time
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from pyotp import TOTP


API_TOKEN = os.environ.get("API_TOKEN", "")
if not API_TOKEN or not API_TOKEN.isascii() or any(char.isspace() for char in API_TOKEN):
    raise RuntimeError("Configure API_TOKEN com um token ASCII sem espaços.")

app = FastAPI(
    title="TOTP Generator API",
    description="API legada para uso com dados de teste.",
    version="1.0.0",
)
security = HTTPBearer(auto_error=False)


class TOTPResponse(BaseModel):
    code: str
    timestamp: int


def verify_token(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
) -> None:
    if credentials is None or not secrets.compare_digest(
        credentials.credentials.encode("utf-8"), API_TOKEN.encode("ascii")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token ausente ou inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.get(
    "/totp",
    dependencies=[Depends(verify_token)],
    responses={
        400: {"description": "Segredo Base32 inválido"},
        401: {"description": "Token ausente ou inválido"},
    },
)
async def generate_totp(secret: str, response: Response) -> TOTPResponse:
    if len(secret) < 16:
        raise HTTPException(status_code=400, detail="Segredo Base32 inválido")

    secret_clean = secret.replace("=", "")
    try:
        base64.b32decode(secret_clean, casefold=True)
        totp = TOTP(secret_clean, interval=30, digits=6, digest="sha1")
        code = totp.now()
    except (binascii.Error, ValueError):
        raise HTTPException(status_code=400, detail="Segredo Base32 inválido") from None

    response.headers["Cache-Control"] = "no-store"
    return TOTPResponse(code=code, timestamp=int(time.time()))


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
