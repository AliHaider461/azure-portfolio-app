import pytest

from app import app
from data.profile import PROFILE


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


@pytest.mark.parametrize("path", ["/", "/projects", "/contact", "/health"])
def test_pages_load(client, path):
    assert client.get(path).status_code == 200


def test_homepage_shows_name(client):
    assert PROFILE["name"] in client.get("/").get_data(as_text=True)


def test_health_reports_ok(client):
    assert client.get("/health").get_json() == {"status": "ok"}
