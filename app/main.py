from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import TaskNotFoundError
from app.repository import InMemoryTaskRepository
from app.routers.tasks import router as tasks_router


def create_app(repository: InMemoryTaskRepository | None = None) -> FastAPI:
    """Application factory used by the server and the test suite."""
    app = FastAPI(
        title="Task Management API",
        description="Simple in-memory task management REST API.",
        version="1.0.0",
    )
    app.state.repository = repository or InMemoryTaskRepository()

    @app.exception_handler(TaskNotFoundError)
    async def task_not_found_handler(
        request: Request, exc: TaskNotFoundError
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(tasks_router)
    return app


app = create_app()
