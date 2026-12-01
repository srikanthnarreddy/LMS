import pytest

from tests.conftest import auth_header

URL = "/api/v1/ticket-monitoring"


@pytest.fixture()
def refs(client, executive):
    """Create one customer, role, team and employee for entries to point at."""
    headers = auth_header(client, "exec1")
    customer = client.post("/api/v1/customers", json={
        "cust_name": "Rahul Sharma", "mobile_no": 9876543210,
    }, headers=headers).json()
    role = client.post("/api/v1/roles", json={"role_name": "Associate"}, headers=headers).json()
    team = client.post("/api/v1/teams", json={"team_name": "Cards"}, headers=headers).json()
    employee = client.post("/api/v1/employees", json={
        "emp_name": "Ravi Shankar", "emp_doj": "2024-07-08", "mobile_no": 9810000005,
    }, headers=headers).json()
    return {
        "headers": headers,
        "entry": {
            "case_id": "TCK-2026-0001",
            "customer_id": customer["cust_id"],
            "role_id": role["role_id"],
            "cust_mobile_no": "9876543210",
            "team_id": team["team_id"],
            "status": "New",
            "handler_id": employee["emp_id"],
            "comments": "Card declined abroad.",
        },
    }


def test_ticket_monitoring_crud_round_trip(client, refs):
    headers, entry = refs["headers"], refs["entry"]

    created = client.post(URL, json=entry, headers=headers)
    assert created.status_code == 201
    body = created.json()
    tm_id = body["tm_id"]
    assert body["date"]  # defaulted to today
    assert body["handler_id"] == entry["handler_id"]

    assert client.get(f"{URL}/{tm_id}", headers=headers).json()["case_id"] == "TCK-2026-0001"
    assert len(client.get(f"{URL}?case_id=TCK-2026-0001", headers=headers).json()) == 1
    assert client.get(f"{URL}?status=Resolved", headers=headers).json() == []

    updated = client.patch(f"{URL}/{tm_id}", json={"status": "Resolved", "comments": "Block lifted."},
                           headers=headers)
    assert updated.status_code == 200
    assert updated.json()["status"] == "Resolved"
    assert updated.json()["case_id"] == "TCK-2026-0001"  # untouched

    assert client.delete(f"{URL}/{tm_id}", headers=headers).status_code == 204
    assert client.get(f"{URL}/{tm_id}", headers=headers).status_code == 404


def test_rejects_unknown_references_and_bad_input(client, refs):
    headers, entry = refs["headers"], refs["entry"]

    for field in ("customer_id", "role_id", "team_id", "handler_id"):
        resp = client.post(URL, json={**entry, field: 999}, headers=headers)
        assert resp.status_code == 400, field

    assert client.post(URL, json={**entry, "status": "  "}, headers=headers).status_code == 422
    assert client.post(URL, json={**entry, "cust_mobile_no": "call me"}, headers=headers).status_code == 422

    tm_id = client.post(URL, json=entry, headers=headers).json()["tm_id"]
    assert client.patch(f"{URL}/{tm_id}", json={"status": None}, headers=headers).status_code == 400


def test_referenced_rows_cannot_be_deleted(client, refs):
    headers, entry = refs["headers"], refs["entry"]
    tm_id = client.post(URL, json=entry, headers=headers).json()["tm_id"]

    blocked = {
        "/api/v1/customers": entry["customer_id"],
        "/api/v1/roles": entry["role_id"],
        "/api/v1/teams": entry["team_id"],
        "/api/v1/employees": entry["handler_id"],
    }
    for base, ref_id in blocked.items():
        resp = client.delete(f"{base}/{ref_id}", headers=headers)
        assert resp.status_code == 409, base
        assert "still referenced" in resp.json()["detail"]
        assert client.get(f"{base}/{ref_id}", headers=headers).status_code == 200  # nothing was lost

    # After the monitoring entry is gone, the referenced rows can be deleted.
    client.delete(f"{URL}/{tm_id}", headers=headers)
    for base, ref_id in blocked.items():
        assert client.delete(f"{base}/{ref_id}", headers=headers).status_code == 204, base


def test_ticket_monitoring_requires_login(client):
    assert client.get(URL).status_code == 401
