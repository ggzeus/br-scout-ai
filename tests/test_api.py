from fastapi.testclient import TestClient

from app.main import app
from app.seed import seed_database


def setup_module() -> None:
    seed_database(reset=True, include_memory=False)


def test_get_teams() -> None:
    client = TestClient(app)
    response = client.get("/teams")
    assert response.status_code == 200
    assert len(response.json()["data"]) >= 10


def test_post_lineup() -> None:
    client = TestClient(app)
    response = client.post(
        "/lineup",
        json={"team": "Flamengo", "formation": "4-3-3", "opponent": "Palmeiras"},
    )
    assert response.status_code == 200
    assert len(response.json()["data"]["starting_xi"]) == 11

