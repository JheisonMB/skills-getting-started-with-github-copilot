import copy
from fastapi.testclient import TestClient
import pytest

from src.app import app, activities

client = TestClient(app)

# Backup original in-memory data and restore before each test
_backup = copy.deepcopy(activities)

@pytest.fixture(autouse=True)
def reset_activities():
    # Arrange: reset activities to original state
    activities.clear()
    activities.update(copy.deepcopy(_backup))
    yield


def test_signup_success():
    # Arrange
    activity = "Chess Club"
    email = "test_user@example.com"

    # Act
    resp = client.post(f"/activities/{activity}/signup?email={email}")

    # Assert
    assert resp.status_code == 200
    assert email in activities[activity]["participants"]
    assert "Signed up" in resp.json()["message"]


def test_signup_duplicate():
    # Arrange
    activity = "Chess Club"
    email = "duplicate@example.com"

    # Act
    first = client.post(f"/activities/{activity}/signup?email={email}")
    second = client.post(f"/activities/{activity}/signup?email={email}")

    # Assert
    assert first.status_code == 200
    assert second.status_code == 400


def test_unregister_participant():
    # Arrange
    activity = "Chess Club"
    email = "remove_me@example.com"

    # Act: sign up then unregister
    signup = client.post(f"/activities/{activity}/signup?email={email}")
    assert signup.status_code == 200
    resp = client.delete(f"/activities/{activity}/participants?email={email}")

    # Assert
    assert resp.status_code == 200
    assert email not in activities[activity]["participants"]
