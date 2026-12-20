from fastapi import FastAPI
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import RequestValidationError

from api.routers.auth import router as auth_router
from api.routers.users import router as users_router
from api.routers.products import router as products_router

from api.exceptions import (
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler
)

app = FastAPI()

# Register Routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(products_router)

# Register Exception Handlers
app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    Exception,
    global_exception_handler
)