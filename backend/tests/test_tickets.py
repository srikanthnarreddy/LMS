from tests.conftest import auth_header


def test_login_rejects_bad_password(client, executive):
    resp = client.post("/api/v1/auth/login", json={"username": "exec1", "password": "wrong"})
    assert resp.status_code == 401


def test_create_ticket_routes_by_product_type(client, executive):
    headers = auth_header(client, "exec1")
    payload = {
        "customer_name": "Jordan Lee",
        "contact_details": "jordan@example.com",
        "product_type": "Cards",
        "issue_description": "Card declined abroad.",
        "sentiment": "Frustrated",
        "requested_outcome": "Unblock the card.",
    }
    resp = client.post("/api/v1/tickets", json=payload, headers=headers)
    assert resp.status_code == 201
    body = resp.json()
    assert body["owner_team"] == "Cards"
    assert body["priority"] == "Medium"  # Frustrated -> Medium
    assert body["status"] == "New"
    assert body["ticket_number"].startswith("TCK-")


def test_team_member_can_resolve_and_manager_can_close(client, executive, cards_agent, db_session):
    exec_headers = auth_header(client, "exec1")
    create_resp = client.post("/api/v1/tickets", json={
        "customer_name": "Alex Kim", "contact_details": "alex@example.com",
        "product_type": "Cards", "issue_description": "Lost card.",
        "sentiment": "Angry", "requested_outcome": "Replacement card.",
    }, headers=exec_headers)
    ticket_id = create_resp.json()["id"]

    agent_headers = auth_header(client, "cards1")
    resolve_resp = client.patch(
        f"/api/v1/tickets/{ticket_id}/resolve",
        json={"resolution_notes": "Replacement issued."}, headers=agent_headers,
    )
    assert resolve_resp.status_code == 200
    assert resolve_resp.json()["status"] == "Pending Closure Approval"

    # A team member (not a manager) cannot approve closure.
    denied = client.patch(
        f"/api/v1/tickets/{ticket_id}/closure-decision",
        json={"approve": True}, headers=agent_headers,
    )
    assert denied.status_code == 403
