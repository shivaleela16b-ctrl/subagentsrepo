from datetime import date, timedelta

import pytest

VALID = {
    "first_name": "Jane", "last_name": "O'Neil-Smith", "email": "jane@example.com",
    "department": "Eng", "position": "Dev", "salary": 5000.5, "hire_date": "2020-01-01",
}


def mk(client, **kw):
    return client.post("/employees", json={**VALID, **kw})


def test_create_success(client):
    r = mk(client)
    assert r.status_code == 201
    b = r.json()
    assert b["id"] == 1 and b["email"] == "jane@example.com" and b["salary"] == 5000.5


def test_create_invalid_email(client):
    assert mk(client, email="nope").status_code == 422


@pytest.mark.parametrize("s", [-1, 0])
def test_create_bad_salary(client, s):
    assert mk(client, salary=s).status_code == 422


def test_create_future_date(client):
    assert mk(client, hire_date=str(date.today() + timedelta(days=1))).status_code == 422


@pytest.mark.parametrize("n", ["", "   ", "J4ne", "Jane!", "a" * 51])
def test_create_bad_names(client, n):
    assert mk(client, first_name=n).status_code == 422
    assert mk(client, last_name=n).status_code == 422


@pytest.mark.parametrize("f", list(VALID))
def test_create_missing_field(client, f):
    d = {k: v for k, v in VALID.items() if k != f}
    assert client.post("/employees", json=d).status_code == 422


def test_create_extra_field(client):
    assert mk(client, foo="bar").status_code == 422


def test_create_duplicate_email(client):
    assert mk(client).status_code == 201
    assert mk(client).status_code == 409
    assert mk(client, email="JANE@Example.COM").status_code == 409


def test_get_by_email(client):
    mk(client)
    r = client.get("/employees/by-email/JANE@example.com")
    assert r.status_code == 200 and r.json()["id"] == 1


def test_get_by_email_not_found(client):
    assert client.get("/employees/by-email/nobody@example.com").status_code == 404


def test_get(client):
    mk(client)
    r = client.get("/employees/1")
    assert r.status_code == 200 and r.json()["first_name"] == "Jane"


def test_get_404(client):
    assert client.get("/employees/99").status_code == 404


def test_list(client):
    assert client.get("/employees").json() == []
    mk(client)
    mk(client, email="b@example.com")
    r = client.get("/employees")
    assert r.status_code == 200 and len(r.json()) == 2


def test_update_partial(client):
    mk(client)
    r = client.put("/employees/1", json={"salary": 9000})
    assert r.status_code == 200
    assert r.json()["salary"] == 9000 and r.json()["first_name"] == "Jane"
    assert client.get("/employees/1").json()["salary"] == 9000


def test_update_404(client):
    assert client.put("/employees/5", json={"salary": 1}).status_code == 404


def test_update_duplicate_email(client):
    mk(client)
    mk(client, email="b@example.com")
    assert client.put("/employees/2", json={"email": "JANE@example.com"}).status_code == 409
    # own email is fine
    assert client.put("/employees/2", json={"email": "b@example.com"}).status_code == 200


def test_update_empty_body(client):
    mk(client)
    assert client.put("/employees/1", json={}).status_code == 422


def test_update_null_value(client):
    mk(client)
    assert client.put("/employees/1", json={"salary": None}).status_code == 422


@pytest.mark.parametrize("body", [
    {"email": "bad"}, {"salary": -5}, {"first_name": "X1"},
    {"hire_date": str(date.today() + timedelta(days=2))}, {"nope": 1},
])
def test_update_invalid(client, body):
    mk(client)
    assert client.put("/employees/1", json=body).status_code == 422


def test_delete(client):
    mk(client)
    assert client.delete("/employees/1").status_code == 204
    assert client.get("/employees/1").status_code == 404


def test_delete_404(client):
    assert client.delete("/employees/1").status_code == 404


@pytest.mark.parametrize("p", ["/docs", "/redoc", "/openapi.json"])
def test_docs(client, p):
    assert client.get(p).status_code == 200
