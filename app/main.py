from fastapi import FastAPI
from .config import settings
from .database import engine
from .models import Base
from .routers import contacts

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.API_TITLE,
        version=settings.API_VERSION,
        swagger_ui_parameters={"defaultModelsExpandDepth": 0},
    )

    Base.metadata.create_all(bind=engine)

    @app.get("/health", tags=["health"])
    def health():
        return {"status": "ok"}

    app.include_router(contacts.router)

    return app

app = create_app()
