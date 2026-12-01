from tests.conftest import auth_header


def test_team_crud_round_trip(client, executive):
    headers = auth_header(client, "exec1")

    created = client.post("/api/v1/teams", json={"team_name": "  Cards  "}, headers=headers)
    assert created.status_code == 201
    team_id = created.json()["team_id"]
    assert created.json()["team_name"] == "Cards"  # surrounding spaces trimmed

    assert client.get(f"/api/v1/teams/{team_id}", headers=headers).json()["team_name"] == "Cards"
    assert len(client.get("/api/v1/teams", headers=headers).json()) == 1

    updated = client.patch(f"/api/v1/teams/{team_id}", json={"team_name": "Credit Cards"}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["team_name"] == "Credit Cards"

    assert client.delete(f"/api/v1/teams/{team_id}", headers=headers).status_code == 204
    assert client.get(f"/api/v1/teams/{team_id}", headers=headers).status_code == 404


def test_duplicate_and_blank_names_rejected(client, executive):
    headers = auth_header(client, "exec1")
    client.post("/api/v1/teams", json={"team_name": "Cards"}, headers=headers)

    assert client.post("/api/v1/teams", json={"team_name": "cards"}, headers=headers).status_code == 409
    assert client.post("/api/v1/teams", json={"team_name": "   "}, headers=headers).status_code == 422


def test_teams_require_login(client):
    assert client.get("/api/v1/teams").status_code == 401
