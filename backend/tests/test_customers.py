from tests.conftest import auth_header

PAYLOAD = {
    "cust_name": "Rahul Sharma",
    "mobile_no": 9876543210,
    "cust_profession": "Software Engineer",
    "cust_salary_range": 1200000,
}


def test_customer_crud_round_trip(client, executive):
    headers = auth_header(client, "exec1")

    created = client.post("/api/v1/customers", json=PAYLOAD, headers=headers)
    assert created.status_code == 201
    body = created.json()
    cust_id = body["cust_id"]
    assert body["mobile_no"] == 9876543210
    assert body["cust_created_date"]  # defaulted to today

    fetched = client.get(f"/api/v1/customers/{cust_id}", headers=headers)
    assert fetched.json()["cust_name"] == "Rahul Sharma"
    assert len(client.get("/api/v1/customers", headers=headers).json()) == 1

    updated = client.patch(f"/api/v1/customers/{cust_id}", json={"cust_salary_range": 1500000}, headers=headers)
    assert updated.status_code == 200
    assert updated.json()["cust_salary_range"] == 1500000
    assert updated.json()["cust_name"] == "Rahul Sharma"  # untouched

    assert client.delete(f"/api/v1/customers/{cust_id}", headers=headers).status_code == 204
    assert client.get(f"/api/v1/customers/{cust_id}", headers=headers).status_code == 404


def test_duplicate_mobile_is_rejected(client, executive):
    headers = auth_header(client, "exec1")
    client.post("/api/v1/customers", json=PAYLOAD, headers=headers)
    dup = client.post("/api/v1/customers", json={**PAYLOAD, "cust_name": "Someone Else"}, headers=headers)
    assert dup.status_code == 409


def test_customers_require_login(client):
    assert client.get("/api/v1/customers").status_code == 401
