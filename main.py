from dotenv import load_dotenv
from fastapi import FastAPI

from infrastructure.db import init_db
from presentation.api.accounts import router as accounts_router
from presentation.api.analytics import router as analytics_router
from presentation.api.auth import router as auth_router
from presentation.api.budgets import router as budgets_router
from presentation.api.categories import router as categories_router
from presentation.api.transactions import router as transactions_router
from presentation.error_handler import register_error_handlers


load_dotenv()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Personal Finance Tracker API",
        version="1.0",
        description=(
            "Clean Architecture backend for a personal finance tracker. "
            "Supports accounts, categorized transactions, monthly budgets, and analytics."
        ),
        docs_url="/swagger",
        redoc_url="/redoc",
        openapi_url="/swagger.json",
    )

    register_error_handlers(app)
    init_db()

    app.include_router(auth_router)
    app.include_router(accounts_router)
    app.include_router(categories_router)
    app.include_router(transactions_router)
    app.include_router(budgets_router)
    app.include_router(analytics_router)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
