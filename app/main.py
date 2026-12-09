from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.modules.register.router import router as register_router

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    docs_url=f"{settings.api_v1_prefix}/docs"
    if settings.environment == "development"
    else None,
    redoc_url=f"{settings.api_v1_prefix}/redoc"
    if settings.environment == "development"
    else None,
    openapi_url=f"{settings.api_v1_prefix}/openapi.json"
    if settings.environment == "development"
    else None,
)


@app.exception_handler(RequestValidationError)
async def _validation_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(status_code=400, content={"message": "Invalid request payload"})


@app.exception_handler(HTTPException)
async def _http_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"message": exc.detail})


app.add_middleware(GZipMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(register_router, prefix=settings.api_v1_prefix)
