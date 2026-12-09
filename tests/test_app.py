"""Access-control and workflow tests. Run from the project folder:  python -m pytest"""
import os
import sys

os.environ["DATABASE_URL"] = "sqlite:///:memory:"   # never touch the real database
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402

import app as traffic  # noqa: E402  (loads the demo users and challans)


@pytest.fixture
def client():
    traffic.app.config["TESTING"] = True
    with traffic.app.test_client() as c:
        yield c


def login(client, username, password, role):
    return client.post("/login", data={"username": username, "password": password, "role": role})


def challan_id(plate):
    with traffic.app.app_context():
        return traffic.Violation.query.filter_by(vehicle_number=plate, status="Unpaid").first().id


def test_pages_need_login(client):
    for url in ("/history", "/add", "/my-challans"):
        assert client.get(url).status_code == 302


def test_officer_can_create_challan(client):
    login(client, "officer", "police123", "officer")
    r = client.post("/add", data={"vehicle_number": "tn 01 zz 9999", "violation_type": "No Helmet",
                                  "location": "Anna Nagar", "date": "2026-12-01", "fine_amount": "500"})
    assert r.status_code == 302
    with traffic.app.app_context():
        v = traffic.Violation.query.filter_by(vehicle_number="TN01ZZ9999").first()
        assert v is not None and v.status == "Unpaid"


def test_citizen_cannot_open_officer_pages(client):
    login(client, "ravi", "ravi123", "citizen")
    assert client.get("/history").headers["Location"].endswith("/my-challans")


def test_citizen_sees_only_own_vehicles(client):
    login(client, "ravi", "ravi123", "citizen")
    page = client.get("/my-challans").get_data(as_text=True)
    assert "TN09AB1234" in page
    assert "TN10CD5678" not in page          # Meena's vehicle


def test_citizen_cannot_pay_someone_elses_challan(client):
    login(client, "ravi", "ravi123", "citizen")
    assert client.get(f"/pay/{challan_id('TN10CD5678')}").status_code == 404


def test_citizen_can_pay_own_challan(client):
    vid = challan_id("TN09AB1234")
    login(client, "ravi", "ravi123", "citizen")
    client.post(f"/pay/{vid}", data={"method": "UPI"})
    with traffic.app.app_context():
        assert traffic.db.session.get(traffic.Violation, vid).status == "Paid"


def test_public_status_needs_matching_vehicle(client):
    vid = challan_id("TN10CD5678")
    wrong = client.get(f"/status?challan={vid}&vehicle=TN09AB1234")
    assert wrong.status_code == 200 and "No challan found" in wrong.get_data(as_text=True)
    right = client.get(f"/status?challan={vid}&vehicle=TN10CD5678")
    assert right.status_code == 302
