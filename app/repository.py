from datetime import datetime, timezone
from threading import Lock

from app.exceptions import TaskNotFoundError
from app.schemas import CompletedFilter, Task, TaskCreate, TaskUpdate


class InMemoryTaskRepository:
    """Thread-safe in-memory store for tasks."""

    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1
        self._lock = Lock()

    def clear(self) -> None:
        with self._lock:
            self._tasks.clear()
            self._next_id = 1

    def create(self, data: TaskCreate) -> Task:
        with self._lock:
            now = datetime.now(timezone.utc)
            task = Task(
                id=self._next_id,
                title=data.title,
                description=data.description,
                completed=data.completed,
                created_at=now,
                updated_at=now,
            )
            self._tasks[task.id] = task
            self._next_id += 1
            return task

    def list(self, completed: CompletedFilter = None) -> list[Task]:
        with self._lock:
            tasks = [self._tasks[task_id] for task_id in sorted(self._tasks)]
            if completed is None:
                return tasks
            return [task for task in tasks if task.completed is completed]

    def get(self, task_id: int) -> Task:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                raise TaskNotFoundError(task_id)
            return task

    def update(self, task_id: int, data: TaskUpdate) -> Task:
        with self._lock:
            existing = self._tasks.get(task_id)
            if existing is None:
                raise TaskNotFoundError(task_id)

            updates = data.model_dump(exclude_unset=True)
            if not updates:
                return existing

            updated = Task.model_validate(
                {
                    **existing.model_dump(),
                    **updates,
                    "updated_at": datetime.now(timezone.utc),
                }
            )
            self._tasks[task_id] = updated
            return updated

    def delete(self, task_id: int) -> None:
        with self._lock:
            if task_id not in self._tasks:
                raise TaskNotFoundError(task_id)
            del self._tasks[task_id]
