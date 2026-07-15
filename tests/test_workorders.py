import pytest
from httpx import AsyncClient
from app.main import app
import uuid

@pytest.mark.asyncio
async def test_workorder_creation():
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
        token = register_resp.json()["access_token"]

        resp = await client.post(
            "/api/v1/workorders",
            json={"title": "测试工单", "description": "测试内容", "priority": "normal"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == "测试工单"
        assert data["status"] == "pending"