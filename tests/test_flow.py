import pytest
from httpx import ASGITransport, AsyncClient
from app.landings.main import app as landings_app
from app.core.main import app as core_app


@pytest.mark.asyncio
async def test_health_checks():
    async with AsyncClient(
        transport=ASGITransport(app=landings_app), base_url="http://test"
    ) as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "landings"}

    async with AsyncClient(
        transport=ASGITransport(app=core_app), base_url="http://test"
    ) as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "core"}


@pytest.mark.asyncio
async def test_unauthorized_access():
    async with AsyncClient(
        transport=ASGITransport(app=landings_app), base_url="http://test"
    ) as ac:
        response = await ac.post("/lead", json={})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_invalid_token():
    async with AsyncClient(
        transport=ASGITransport(app=landings_app), base_url="http://test"
    ) as ac:
        response = await ac.post(
            "/lead", json={}, headers={"Authorization": "Bearer invalid-token"}
        )
    assert response.status_code == 401
