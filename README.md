# Task Management REST API

A small FastAPI service for creating, listing, updating, and deleting tasks. Tasks are stored in memory, so data resets when the process restarts.

## Requirements

- Python 3.12 or later
- `pip`

## Setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the virtual environment with `.venv\Scripts\activate`.

## Run the API

```bash
uvicorn app.main:app --reload
```

The server listens on [http://127.0.0.1:8000](http://127.0.0.1:8000).

- Interactive docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- OpenAPI schema: [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)
- Health check: `GET /health`

## Run the tests

```bash
pytest
```

Each test uses a fresh in-memory store, so cases stay isolated.

## API

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/tasks` | Create a task |
| `GET` | `/tasks` | List tasks, optionally filtered by `completed` |
| `GET` | `/tasks/{task_id}` | Get one task |
| `PATCH` | `/tasks/{task_id}` | Partially update a task |
| `DELETE` | `/tasks/{task_id}` | Delete a task |

### Create a task

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write tests", "description": "Cover CRUD paths"}'
```

`title` is required, must be non-blank, and is limited to 200 characters after surrounding whitespace is trimmed. `description` is optional, trimmed the same way, and limited to 2000 characters. A blank description is stored as `null`. `completed` defaults to `false`.

### List tasks

```bash
curl http://127.0.0.1:8000/tasks
curl "http://127.0.0.1:8000/tasks?completed=true"
curl "http://127.0.0.1:8000/tasks?completed=false"
```

Tasks return in ascending `id` order. Omit `completed` to list all tasks. Pass `completed=true` for completed tasks or `completed=false` for incomplete tasks. Matching is case-insensitive, and FastAPI also accepts `1`/`0`, `yes`/`no`, and `on`/`off`. Other values, including an empty string, return `422 Unprocessable Entity`.

### Update a task

```bash
curl -X PATCH http://127.0.0.1:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

Omitted fields stay unchanged. Send `"description": null` to clear a description. `title` and `completed` cannot be `null`.

## Error handling

- `422 Unprocessable Entity` for invalid request bodies or query parameters, such as a missing or blank title, a `null` title or completed flag, a value that exceeds its length limit after trimming, or a non-boolean `completed` query value on `GET /tasks`
- `404 Not Found` when a task id does not exist, with a body like `{"detail": "Task 99 not found"}`

## Project structure

```
app/
  main.py           # FastAPI application factory and error handlers
  schemas.py        # Request and response models with validation
  repository.py     # In-memory task store
  exceptions.py     # Domain errors
  routers/tasks.py  # Task endpoints
tests/
  conftest.py       # Test client and isolated repository fixtures
  test_tasks.py     # API tests
requirements.txt
pytest.ini
README.md
```
