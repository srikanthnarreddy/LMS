import pytest

from tests.conftest import auth_header


@pytest.fixture()
def setup(client, executive):
    """Log in and create the team and roles employees point at."""
    headers = auth_header(client, "exec1")
    team_id = client.post("/api/v1/teams", json={"team_name": "Cards"}, headers=headers).json()["team_id"]
    manager_role = client.post("/api/v1/roles", json={"role_name": "Manager"}, headers=headers).json()["role_id"]
    senior_role = client.post("/api/v1/roles", json={"role_name": "Senior Associate"},
                              headers=headers).json()["role_id"]
    manager = {
        "team_id": team_id, "emp_name": "Sameer Kulkarni", "emp_role": manager_role,
        "emp_doj": "2020-04-01", "mobile_no": 9810000001, "emp_relieving": 0,
    }
    return {"headers": headers, "team_id": team_id, "senior_role": senior_role, "manager": manager}


def test_employee_crud_round_trip(client, setup):
    headers, team_id = setup["headers"], setup["team_id"]

    mgr = client.post("/api/v1/employees", json=setup["manager"], headers=headers)
    assert mgr.status_code == 201
    mgr_id = mgr.json()["emp_id"]

    report = client.post("/api/v1/employees", json={
        "team_id": team_id, "emp_name": "Arjun Mehta", "emp_role": setup["senior_role"],
        "emp_doj": "2022-01-10", "mobile_no": 9810000003, "emp_manager": mgr_id,
    }, headers=headers)
    assert report.status_code == 201
    emp_id = report.json()["emp_id"]
    assert report.json()["emp_manager"] == mgr_id

    assert client.get(f"/api/v1/employees/{emp_id}", headers=headers).json()["emp_name"] == "Arjun Mehta"
    assert len(client.get(f"/api/v1/employees?team_id={team_id}", headers=headers).json()) == 2
    assert client.get("/api/v1/employees?team_id=99", headers=headers).json() == []

    updated = client.patch(f"/api/v1/employees/{emp_id}", json={"emp_relieving": 1}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["emp_relieving"] == 1
    assert updated.json()["emp_name"] == "Arjun Mehta"  # untouched

    # Deleting the manager clears the report's emp_manager instead of failing.
    assert client.delete(f"/api/v1/employees/{mgr_id}", headers=headers).status_code == 204
    assert client.get(f"/api/v1/employees/{emp_id}", headers=headers).json()["emp_manager"] is None

    assert client.delete(f"/api/v1/employees/{emp_id}", headers=headers).status_code == 204
    assert client.get(f"/api/v1/employees/{emp_id}", headers=headers).status_code == 404


def test_rejects_duplicate_mobile_and_bad_references(client, setup):
    headers, manager = setup["headers"], setup["manager"]
    emp_id = client.post("/api/v1/employees", json=manager, headers=headers).json()["emp_id"]

    dup = client.post("/api/v1/employees", json={**manager, "emp_name": "Someone"}, headers=headers)
    assert dup.status_code == 409

    other = {**manager, "mobile_no": 9810000099}
    assert client.post("/api/v1/employees", json={**other, "emp_manager": 999}, headers=headers).status_code == 400
    assert client.post("/api/v1/employees", json={**other, "team_id": 999}, headers=headers).status_code == 400
    assert client.post("/api/v1/employees", json={**other, "emp_role": 999}, headers=headers).status_code == 400
    assert client.patch(f"/api/v1/employees/{emp_id}", json={"team_id": 999}, headers=headers).status_code == 400

    self_mgr = client.patch(f"/api/v1/employees/{emp_id}", json={"emp_manager": emp_id}, headers=headers)
    assert self_mgr.status_code == 400


def test_team_and_role_in_use_cannot_be_deleted(client, setup):
    headers, manager = setup["headers"], setup["manager"]
    emp_id = client.post("/api/v1/employees", json=manager, headers=headers).json()["emp_id"]

    assert client.delete(f"/api/v1/teams/{manager['team_id']}", headers=headers).status_code == 409
    assert client.delete(f"/api/v1/roles/{manager['emp_role']}", headers=headers).status_code == 409

    # Once nothing points at them any more, they can be deleted.
    client.delete(f"/api/v1/employees/{emp_id}", headers=headers)
    assert client.delete(f"/api/v1/teams/{manager['team_id']}", headers=headers).status_code == 204
    assert client.delete(f"/api/v1/roles/{manager['emp_role']}", headers=headers).status_code == 204


def test_employees_require_login(client):
    assert client.get("/api/v1/employees").status_code == 401
