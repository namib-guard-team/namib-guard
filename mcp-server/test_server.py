import asyncio
import sys
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import patch

import httpx
from fastmcp import Client
from fastmcp.exceptions import ToolError
from server import mcp

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class ServerStartupTest(unittest.IsolatedAsyncioTestCase):
    async def test_initializes_over_stdio_with_api_configuration(self):
        parameters = StdioServerParameters(
            command=sys.executable,
            args=[str(Path(__file__).with_name("server.py"))],
            env={"NG_API_BASE_URL": "http://127.0.0.1:9876/api/v1/", "NG_API_TOKEN": ""},
        )
        async with stdio_client(parameters) as (read, write):
            async with ClientSession(read, write) as session:
                async with asyncio.timeout(15):
                    result = await session.initialize()
                self.assertEqual(result.serverInfo.name, "Namib Guard")


class ReadToolsTest(unittest.IsolatedAsyncioTestCase):
    async def test_read_tools_forward_requests_and_preserve_api_data(self):
        requests = []

        def respond(request):
            requests.append(request)
            return httpx.Response(200, json={"simulated": True, "value": None, "path": request.url.path})

        tools = [
            ("get_health_status", {"explorer_id": 7}, "health-status", {"explorer_id": "7"}),
            ("get_resources", {}, "resources", {}),
            ("get_weather", {}, "weather", {}),
            ("get_alerts", {"status": "active"}, "alerts", {"status": "active"}),
            ("get_mission_status", {"mission_id": 3}, "missions/3", {}),
            ("get_risk_assessment", {}, "risk-assessment", {}),
        ]
        client_factory = partial(httpx.AsyncClient, transport=httpx.MockTransport(respond))
        env = {"NG_API_BASE_URL": "http://backend.test/api/v1/", "NG_API_TOKEN": "test-token"}
        with patch.dict("os.environ", env), patch("server.httpx.AsyncClient", client_factory):
            async with Client(mcp) as client:
                for name, args, path, query in tools:
                    with self.subTest(tool=name):
                        result = await client.call_tool(name, args)
                        request = requests[-1]
                        expected_path = f"/api/v1/{path}"
                        self.assertEqual(request.method, "GET")
                        self.assertEqual(request.url.path, expected_path)
                        self.assertEqual(dict(request.url.params), query)
                        self.assertEqual(request.headers["Authorization"], "Bearer test-token")
                        self.assertEqual(result.data, {"simulated": True, "value": None, "path": expected_path})
        self.assertEqual(len(requests), len(tools))

    async def test_api_error_is_reported_as_tool_error(self):
        transport = httpx.MockTransport(lambda request: httpx.Response(404, json={"detail": "Missing"}))
        client_factory = partial(httpx.AsyncClient, transport=transport)
        with patch("server.httpx.AsyncClient", client_factory):
            async with Client(mcp) as client:
                with self.assertRaisesRegex(ToolError, "HTTP 404"):
                    await client.call_tool("get_mission_status", {"mission_id": 999})
