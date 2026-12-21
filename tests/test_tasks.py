import pytest
from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task(client: TestClient) -> None:
    response = client.post(
        "/tasks",
        json={"title": "Write tests", "description": "Cover CRUD paths"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Write tests"
    assert body["description"] == "Cover CRUD paths"
    assert body["completed"] is False
    assert "created_at" in body
    assert "updated_at" in body


def test_create_task_strips_title_and_blank_description(client: TestClient) -> None:
    response = client.post(
        "/tasks",
        json={"title": "  Buy milk  ", "description": "   "},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Buy milk"
    assert body["description"] is None


def test_create_task_requires_title(client: TestClient) -> None:
    response = client.post("/tasks", json={"description": "Missing title"})
    assert response.status_code == 422


def test_create_task_rejects_blank_title(client: TestClient) -> None:
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 422


def test_create_task_rejects_unknown_fields(client: TestClient) -> None:
    response = client.post(
        "/tasks",
        json={"title": "Valid", "priority": "high"},
    )
    assert response.status_code == 422


def test_list_tasks_empty(client: TestClient) -> None:
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_returns_created_items_in_id_order(client: TestClient) -> None:
    client.post("/tasks", json={"title": "First"})
    client.post("/tasks", json={"title": "Second", "completed": True})

    response = client.get("/tasks")

    assert response.status_code == 200
    body = response.json()
    assert [task["title"] for task in body] == ["First", "Second"]
    assert body[1]["completed"] is True


def _create_mixed_tasks(client: TestClient) -> None:
    client.post("/tasks", json={"title": "Open 1", "completed": False})
    client.post("/tasks", json={"title": "Done 1", "completed": True})
    client.post("/tasks", json={"title": "Open 2", "completed": False})
    client.post("/tasks", json={"title": "Done 2", "completed": True})


def test_list_tasks_without_filter_returns_all_in_id_order(client: TestClient) -> None:
    _create_mixed_tasks(client)

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [1, 2, 3, 4]


def test_list_tasks_filters_completed_true_in_id_order(client: TestClient) -> None:
    _create_mixed_tasks(client)

    response = client.get("/tasks", params={"completed": "true"})

    assert response.status_code == 200
    body = response.json()
    assert [(task["id"], task["title"]) for task in body] == [
        (2, "Done 1"),
        (4, "Done 2"),
    ]
    assert all(task["completed"] is True for task in body)


def test_list_tasks_filters_completed_false_in_id_order(client: TestClient) -> None:
    _create_mixed_tasks(client)

    response = client.get("/tasks", params={"completed": "false"})

    assert response.status_code == 200
    body = response.json()
    assert [(task["id"], task["title"]) for task in body] == [
        (1, "Open 1"),
        (3, "Open 2"),
    ]
    assert all(task["completed"] is False for task in body)


def test_list_tasks_filter_returns_empty_when_no_tasks_match(
    client: TestClient,
) -> None:
    client.post("/tasks", json={"title": "Open only", "completed": False})

    response = client.get("/tasks", params={"completed": "true"})

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_reflects_completion_updates(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Flip me"}).json()

    assert len(client.get("/tasks", params={"completed": "false"}).json()) == 1
    assert client.get("/tasks", params={"completed": "true"}).json() == []

    patch_response = client.patch(
        f"/tasks/{created['id']}", json={"completed": True}
    )
    assert patch_response.status_code == 200

    assert client.get("/tasks", params={"completed": "false"}).json() == []
    completed_tasks = client.get("/tasks", params={"completed": "true"}).json()
    assert [task["id"] for task in completed_tasks] == [created["id"]]


@pytest.mark.parametrize("raw_value", ["invalid", "maybe", "2", "", "null"])
def test_list_tasks_rejects_invalid_completed_filter(
    client: TestClient, raw_value: str
) -> None:
    response = client.get("/tasks", params={"completed": raw_value})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "completed"]


def test_get_task(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Read docs"}).json()

    response = client.get(f"/tasks/{created['id']}")

    assert response.status_code == 200
    assert response.json()["title"] == "Read docs"


def test_get_missing_task_returns_404(client: TestClient) -> None:
    response = client.get("/tasks/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task 99 not found"}


def test_update_task_partial(client: TestClient) -> None:
    created = client.post(
        "/tasks",
        json={"title": "Draft", "description": "Initial"},
    ).json()

    response = client.patch(
        f"/tasks/{created['id']}",
        json={"completed": True, "description": "Updated"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Draft"
    assert body["description"] == "Updated"
    assert body["completed"] is True
    assert body["updated_at"] >= body["created_at"]


def test_update_task_empty_payload_leaves_task_unchanged(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Keep me"}).json()

    response = client.patch(f"/tasks/{created['id']}", json={})

    assert response.status_code == 200
    assert response.json()["title"] == "Keep me"
    assert response.json()["completed"] is False


def test_update_missing_task_returns_404(client: TestClient) -> None:
    response = client.patch("/tasks/7", json={"completed": True})
    assert response.status_code == 404
    assert response.json() == {"detail": "Task 7 not found"}


def test_update_task_rejects_blank_title(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Original"}).json()

    response = client.patch(f"/tasks/{created['id']}", json={"title": " "})

    assert response.status_code == 422


def test_update_task_rejects_null_title_and_completed(client: TestClient) -> None:
    created = client.post(
        "/tasks",
        json={"title": "Original", "description": "Keep", "completed": False},
    ).json()

    title_response = client.patch(f"/tasks/{created['id']}", json={"title": None})
    completed_response = client.patch(
        f"/tasks/{created['id']}", json={"completed": None}
    )
    stored = client.get(f"/tasks/{created['id']}")

    assert title_response.status_code == 422
    assert completed_response.status_code == 422
    assert stored.status_code == 200
    assert stored.json()["title"] == "Original"
    assert stored.json()["completed"] is False
    assert stored.json()["description"] == "Keep"


def test_update_task_clears_description_with_null(client: TestClient) -> None:
    created = client.post(
        "/tasks",
        json={"title": "Original", "description": "Remove me"},
    ).json()

    response = client.patch(f"/tasks/{created['id']}", json={"description": None})

    assert response.status_code == 200
    assert response.json()["description"] is None
    assert response.json()["title"] == "Original"


def test_create_task_applies_length_limits_after_stripping(client: TestClient) -> None:
    title = f" {'a' * 200} "
    description = " " * 2001

    response = client.post(
        "/tasks",
        json={"title": title, "description": description},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "a" * 200
    assert body["description"] is None


def test_create_task_rejects_title_longer_than_limit_after_stripping(
    client: TestClient,
) -> None:
    response = client.post("/tasks", json={"title": f" {'a' * 201} "})
    assert response.status_code == 422


def test_update_task_applies_length_limits_after_stripping(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Original"}).json()

    response = client.patch(
        f"/tasks/{created['id']}",
        json={"title": f" {'b' * 200} ", "description": " " * 2001},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "b" * 200
    assert body["description"] is None


def test_delete_task(client: TestClient) -> None:
    created = client.post("/tasks", json={"title": "Remove me"}).json()

    delete_response = client.delete(f"/tasks/{created['id']}")
    list_response = client.get("/tasks")
    get_response = client.get(f"/tasks/{created['id']}")

    assert delete_response.status_code == 204
    assert list_response.json() == []
    assert get_response.status_code == 404


def test_delete_missing_task_returns_404(client: TestClient) -> None:
    response = client.delete("/tasks/3")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task 3 not found"}
