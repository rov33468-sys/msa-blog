import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from .database import init_db
from .routes.public import router as public_router
from .routes.admin import router as admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="MSS UEMK Blog Platform", lifespan=lifespan)

# Templates for error pages
_templates = Jinja2Templates(directory="templates")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Routers – admin first to avoid route conflicts
app.include_router(admin_router, tags=["admin"])
app.include_router(public_router, tags=["public"])


# Custom error handler for 404 (and other HTTP errors)
@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return _templates.TemplateResponse(
            "404.html",
            {"request": request, "current_page": ""},
            status_code=404,
        )
    # For non-404 errors, return a plain response
    return HTMLResponse(content=str(exc.detail), status_code=exc.status_code)


# Handle validation errors (e.g., invalid path params) as 404
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Path parameter validation failures (e.g., /invalid-path not matching Literal type)
    # should show 404 page, not a raw JSON 422 error
    return _templates.TemplateResponse(
        "404.html",
        {"request": request, "current_page": ""},
        status_code=404,
    )
