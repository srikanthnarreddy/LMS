from tests.conftest import auth_header


def test_role_crud_round_trip(client, executive):
    headers = auth_header(client, "exec1")

    created = client.post("/api/v1/roles", json={"role_name": "  Manager  "}, headers=headers)
    assert created.status_code == 201
    role_id = created.json()["role_id"]
    assert created.json()["role_name"] == "Manager"  # surrounding spaces trimmed

    assert client.get(f"/api/v1/roles/{role_id}", headers=headers).json()["role_name"] == "Manager"
    assert len(client.get("/api/v1/roles", headers=headers).json()) == 1

    updated = client.patch(f"/api/v1/roles/{role_id}", json={"role_name": "Team Lead"}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["role_name"] == "Team Lead"

    assert client.delete(f"/api/v1/roles/{role_id}", headers=headers).status_code == 204
    assert client.get(f"/api/v1/roles/{role_id}", headers=headers).status_code == 404


def test_duplicate_and_blank_names_rejected(client, executive):
    headers = auth_header(client, "exec1")
    client.post("/api/v1/roles", json={"role_name": "Manager"}, headers=headers)

    assert client.post("/api/v1/roles", json={"role_name": "manager"}, headers=headers).status_code == 409
    assert client.post("/api/v1/roles", json={"role_name": "   "}, headers=headers).status_code == 422


def test_roles_require_login(client):
    assert client.get("/api/v1/roles").status_code == 401
