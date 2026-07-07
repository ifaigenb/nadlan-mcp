"""In-process smoke tests for the HTTP transport."""

import httpx
import pytest

from nadlan_mcp.fastmcp_server import mcp


@pytest.mark.anyio
async def test_http_health_endpoint_reports_service_status():
    """The production ASGI app exposes the documented health endpoint."""
    transport = httpx.ASGITransport(app=mcp.streamable_http_app())

    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "nadlan-mcp"}
