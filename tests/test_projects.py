import pytest

from tests.conftest import register_and_login

URL = "/api/v1/projects"


def create(client, auth, **fields):
    body = {"name": "Portfolio", "description": "My site", **fields}
    return client.post(URL, json=body, headers=auth)


@pytest.mark.parametrize(
    "method,path",
    [
        ("get", URL),
        ("post", URL),
        ("get", f"{URL}/1"),
        ("patch", f"{URL}/1"),
        ("delete", f"{URL}/1"),
    ],
)
def test_every_project_route_requires_login(client, method, path):
    res = getattr(client, method)(path, json={})
    assert res.status_code == 401


def test_create_and_get_project(client, auth):
    res = create(client, auth)
    assert res.status_code == 201
    project = res.get_json()
    assert project["name"] == "Portfolio"
    assert project["status"] == "planned"  # default

    res = client.get(f"{URL}/{project['id']}", headers=auth)
    assert res.status_code == 200
    assert res.get_json()["description"] == "My site"


def test_create_validates_input(client, auth):
    res = client.post(URL, json={"name": "  ", "status": "done", "owner_id": 5}, headers=auth)
    assert res.status_code == 422
    details = res.get_json()["error"]["details"]
    assert {"name", "status", "unknown_fields"} <= set(details)


def test_patch_updates_only_given_fields(client, auth):
    pid = create(client, auth).get_json()["id"]
    res = client.patch(f"{URL}/{pid}", json={"status": "in_progress"}, headers=auth)
    assert res.status_code == 200
    body = res.get_json()
    assert body["status"] == "in_progress"
    assert body["name"] == "Portfolio"


def test_patch_with_empty_body_is_rejected(client, auth):
    pid = create(client, auth).get_json()["id"]
    assert client.patch(f"{URL}/{pid}", json={}, headers=auth).status_code == 422


def test_delete_project(client, auth):
    pid = create(client, auth).get_json()["id"]
    assert client.delete(f"{URL}/{pid}", headers=auth).status_code == 204
    assert client.get(f"{URL}/{pid}", headers=auth).status_code == 404


def test_users_cannot_see_or_change_each_others_projects(client, auth):
    pid = create(client, auth).get_json()["id"]
    other = register_and_login(client, "someone_else", "another-pass-1")

    assert client.get(f"{URL}/{pid}", headers=other).status_code == 404
    assert client.patch(f"{URL}/{pid}", json={"name": "hacked"}, headers=other).status_code == 404
    assert client.delete(f"{URL}/{pid}", headers=other).status_code == 404
    assert client.get(URL, headers=other).get_json()["total"] == 0
    # The owner's project is untouched
    assert client.get(f"{URL}/{pid}", headers=auth).get_json()["name"] == "Portfolio"


def test_list_is_paginated_and_filterable(client, auth):
    for i in range(5):
        create(client, auth, name=f"P{i}", status="completed" if i % 2 else "planned")

    page = client.get(f"{URL}?per_page=2&page=2", headers=auth).get_json()
    assert page["total"] == 5 and page["pages"] == 3 and len(page["items"]) == 2

    done = client.get(f"{URL}?status=completed", headers=auth).get_json()
    assert done["total"] == 2
    assert all(p["status"] == "completed" for p in done["items"])


def test_bad_pagination_and_filter_values(client, auth):
    assert client.get(f"{URL}?per_page=500", headers=auth).status_code == 400
    assert client.get(f"{URL}?page=abc", headers=auth).status_code == 400
    assert client.get(f"{URL}?status=done", headers=auth).status_code == 400
