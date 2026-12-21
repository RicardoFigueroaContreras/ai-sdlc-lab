from fastapi import APIRouter, Depends, Query, Request, status

from app.repository import InMemoryTaskRepository
from app.schemas import CompletedFilter, Task, TaskCreate, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_repository(request: Request) -> InMemoryTaskRepository:
    return request.app.state.repository


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    repository: InMemoryTaskRepository = Depends(get_repository),
) -> Task:
    return repository.create(payload)


@router.get("", response_model=list[Task])
def list_tasks(
    completed: CompletedFilter = Query(
        default=None,
        description="Return only completed (true) or incomplete (false) tasks.",
    ),
    repository: InMemoryTaskRepository = Depends(get_repository),
) -> list[Task]:
    return repository.list(completed=completed)


@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    repository: InMemoryTaskRepository = Depends(get_repository),
) -> Task:
    return repository.get(task_id)


@router.patch("/{task_id}", response_model=Task)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    repository: InMemoryTaskRepository = Depends(get_repository),
) -> Task:
    return repository.update(task_id, payload)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    repository: InMemoryTaskRepository = Depends(get_repository),
) -> None:
    repository.delete(task_id)
