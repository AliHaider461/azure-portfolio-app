import pytest

from app import app
from data.profile import PROFILE


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def page(client, path):
    return client.get(path).get_data(as_text=True)


@pytest.mark.parametrize("path", ["/", "/projects", "/contact", "/health"])
def test_pages_load(client, path):
    assert client.get(path).status_code == 200


def test_homepage_shows_name(client):
    assert PROFILE["name"] in page(client, "/")


def test_skills_listed(client):
    html = page(client, "/")
    for group in PROFILE["skill_groups"]:
        for skill in group["items"]:
            assert skill in html


def test_projects_have_no_empty_links(client):
    html = page(client, "/projects")
    assert 'href=""' not in html
    for project in PROFILE["projects"]:
        assert project["name"] in html


def test_in_development_badge(client):
    assert "In development" in page(client, "/projects")


def test_contact_has_no_placeholders(client):
    assert "example.com" not in page(client, "/contact")


def test_unknown_page_shows_friendly_404(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert "home page" in response.get_data(as_text=True)


def test_health_reports_ok(client):
    assert client.get("/health").get_json() == {"status": "ok"}
