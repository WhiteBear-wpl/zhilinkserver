import pytest
from httpx import AsyncClient
from app.main import app
import uuid

@pytest.mark.asyncio
async def test_register_and_login():
    async with AsyncClient(app=app, base_url="http://test") as client:
        username = f"testuser{uuid.uuid4().hex[:6]}"
        password = "testpass123"

        register_resp = await client.post(
            "/api/v1/auth/register",
            json={
                "username": username,
                "password": password,
                "role": "customer",
            },
        )
        assert register_resp.status_code == 201
        assert "access_token" in register_resp.json()

        login_resp = await client.post(
            "/api/v1/auth/login",
            json={"username": username, "password": password},
        )
        assert login_resp.status_code == 200
        assert "access_token" in login_resp.json()