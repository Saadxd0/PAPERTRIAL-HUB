import pytest
import pytest_asyncio


@pytest.mark.asyncio
async def test_register_user(client):
    resp = await client.post("/api/v1/auth/register", json={
        "email": "newuser@test.com",
        "username": "newuser",
        "full_name": "New User",
        "password": "NewPass1",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "newuser@test.com"
    assert data["role"] == "employee"


@pytest.mark.asyncio
async def test_register_duplicate_email(client, employee_user):
    resp = await client.post("/api/v1/auth/register", json={
        "email": "employee@test.com",
        "username": "other",
        "full_name": "Other",
        "password": "OtherPass1",
    })
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_login_success(client, employee_user):
    resp = await client.post("/api/v1/auth/login", json={
        "email": "employee@test.com",
        "password": "EmpPass1",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client, employee_user):
    resp = await client.post("/api/v1/auth/login", json={
        "email": "employee@test.com",
        "password": "WrongPass",
    })
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_get_me(client, employee_user):
    login = await client.post("/api/v1/auth/login", json={
        "email": "employee@test.com",
        "password": "EmpPass1",
    })
    token = login.json()["access_token"]
    resp = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "employee@test.com"
