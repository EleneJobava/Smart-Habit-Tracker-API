from datetime import datetime

from fastapi.testclient import TestClient


class TestHabitsAPI:
    def test_create_habit(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/habits",
            json={
                "name": "Morning Run",
                "description": "Run 5km every morning",
                "category": "Fitness",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Morning Run"
        assert data["habit_type"] == "boolean"

    def test_create_habit_with_goal(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/habits",
            json={
                "name": "Read Pages",
                "description": "Read at least 20 pages daily",
                "category": "Learning",
                "habit_type": "numeric",
                "user_id": 1,
                "goal": {
                    "target_value": 20.0,
                    "unit": "pages",
                },
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["goal"]["target_value"] == 20.0
        assert data["goal"]["unit"] == "pages"

    def test_list_habits(self, client: TestClient) -> None:
        client.post(
            "/api/v1/habits",
            json={
                "name": "Habit 1",
                "description": "First habit",
                "category": "Health",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        client.post(
            "/api/v1/habits",
            json={
                "name": "Habit 2",
                "description": "Second habit",
                "category": "Learning",
                "habit_type": "numeric",
                "user_id": 1,
            },
        )

        response = client.get("/api/v1/habits?user_id=1")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_habit(self, client: TestClient) -> None:
        create_response = client.post(
            "/api/v1/habits",
            json={
                "name": "Exercise",
                "description": "Daily exercise",
                "category": "Fitness",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        habit_id = create_response.json()["id"]

        response = client.get(f"/api/v1/habits/{habit_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Exercise"

    def test_get_nonexistent_habit(self, client: TestClient) -> None:
        response = client.get("/api/v1/habits/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

    def test_update_habit(self, client: TestClient) -> None:
        create_response = client.post(
            "/api/v1/habits",
            json={
                "name": "Original Name",
                "description": "Original description",
                "category": "Health",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        habit_id = create_response.json()["id"]

        response = client.put(
            f"/api/v1/habits/{habit_id}",
            json={
                "name": "Updated Name",
                "description": "Updated description",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["description"] == "Updated description"

    def test_delete_habit(self, client: TestClient) -> None:
        create_response = client.post(
            "/api/v1/habits",
            json={
                "name": "To Delete",
                "description": "This will be deleted",
                "category": "Health",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        habit_id = create_response.json()["id"]

        response = client.delete(f"/api/v1/habits/{habit_id}")

        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"]

        get_response = client.get(f"/api/v1/habits/{habit_id}")
        assert get_response.status_code == 404

    def test_add_subhabit(self, client: TestClient) -> None:
        parent_response = client.post(
            "/api/v1/habits",
            json={
                "name": "Morning Routine",
                "description": "My morning routine",
                "category": "Lifestyle",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        parent_id = parent_response.json()["id"]

        response = client.post(
            f"/api/v1/habits/{parent_id}/subhabits",
            json={
                "name": "Brush Teeth",
                "description": "Brush teeth",
                "category": "Health",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["parent_id"] == parent_id


class TestProgressAPI:
    def test_log_progress(self, client: TestClient) -> None:
        habit_response = client.post(
            "/api/v1/habits",
            json={
                "name": "Exercise",
                "description": "Daily exercise",
                "category": "Fitness",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        habit_id = habit_response.json()["id"]

        response = client.post(
            f"/api/v1/habits/{habit_id}/logs",
            json={
                "habit_id": habit_id,
                "date": datetime.utcnow().isoformat(),
                "value": 1.0,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["value"] == 1.0

    def test_log_progress_with_notes(self, client: TestClient) -> None:
        habit_response = client.post(
            "/api/v1/habits",
            json={
                "name": "Read",
                "description": "Daily reading",
                "category": "Learning",
                "habit_type": "numeric",
                "user_id": 1,
            },
        )
        habit_id = habit_response.json()["id"]

        response = client.post(
            f"/api/v1/habits/{habit_id}/logs",
            json={
                "habit_id": habit_id,
                "date": datetime.utcnow().isoformat(),
                "value": 25.0,
                "notes": "Great chapter today",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["notes"] == "Great chapter today"

    def test_log_progress_habit_id_mismatch(self, client: TestClient) -> None:
        habit_response = client.post(
            "/api/v1/habits",
            json={
                "name": "Exercise",
                "description": "Daily exercise",
                "category": "Fitness",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        habit_id = habit_response.json()["id"]

        response = client.post(
            f"/api/v1/habits/{habit_id}/logs",
            json={
                "habit_id": "00000000-0000-0000-0000-000000000000",
                "date": datetime.utcnow().isoformat(),
                "value": 1.0,
            },
        )

        assert response.status_code == 400

    def test_get_logs(self, client: TestClient) -> None:
        habit_response = client.post(
            "/api/v1/habits",
            json={
                "name": "Exercise",
                "description": "Daily exercise",
                "category": "Fitness",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        habit_id = habit_response.json()["id"]

        client.post(
            f"/api/v1/habits/{habit_id}/logs",
            json={
                "habit_id": habit_id,
                "date": datetime.utcnow().isoformat(),
                "value": 1.0,
            },
        )

        response = client.get(f"/api/v1/habits/{habit_id}/logs")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1


class TestStatisticsAPI:
    def test_get_statistics(self, client: TestClient) -> None:
        habit_response = client.post(
            "/api/v1/habits",
            json={
                "name": "Exercise",
                "description": "Daily exercise",
                "category": "Fitness",
                "habit_type": "boolean",
                "user_id": 1,
            },
        )
        habit_id = habit_response.json()["id"]

        client.post(
            f"/api/v1/habits/{habit_id}/logs",
            json={
                "habit_id": habit_id,
                "date": datetime.utcnow().isoformat(),
                "value": 1.0,
            },
        )

        response = client.get(f"/api/v1/habits/{habit_id}/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total_logs"] == 1
        assert "current_streak" in data
        assert "completion_rate" in data

    def test_get_statistics_nonexistent_habit(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/habits/00000000-0000-0000-0000-000000000000/stats"
        )
        assert response.status_code == 404


class TestRootEndpoints:
    def test_root(self, client: TestClient) -> None:
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()

    def test_health_check(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
