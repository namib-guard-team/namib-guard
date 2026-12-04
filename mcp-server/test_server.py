import asyncio
import json
import sys
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import patch

import httpx
from fastmcp import Client
from fastmcp.client.elicitation import ElicitResult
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

    async def test_unavailable_or_invalid_api_data_is_reported_as_tool_error(self):
        def offline(request):
            raise httpx.ConnectError("offline", request=request)

        def invalid_json(_request):
            return httpx.Response(200, text="invalid")

        def unexpected_shape(_request):
            return httpx.Response(200, json=[])

        for respond, message in (
            (offline, "inaccessible"),
            (invalid_json, "JSON invalide"),
            (unexpected_shape, "format inattendu"),
        ):
            with self.subTest(message=message):
                factory = partial(httpx.AsyncClient, transport=httpx.MockTransport(respond))
                with patch("server.httpx.AsyncClient", factory):
                    async with Client(mcp) as client:
                        with self.assertRaisesRegex(ToolError, message):
                            await client.call_tool("get_weather")


class CreateTaskTest(unittest.IsolatedAsyncioTestCase):
    async def test_confirmation_validation_and_backend_permissions(self):
        requests = []
        prompts = []
        response_status = 201
        choice = ElicitResult(action="decline")

        def respond(request):
            requests.append(request)
            return httpx.Response(response_status, json={"id": 81} if response_status == 201 else {})

        async def confirm(message, _schema, _params, _context):
            prompts.append(message)
            return choice

        factory = partial(httpx.AsyncClient, transport=httpx.MockTransport(respond))
        args = {"mission_id": 1, "title": "  Verify radio  ", "checklist": "technical", "mandatory": True}
        with patch("server.httpx.AsyncClient", factory), patch.dict("os.environ", {"NG_API_TOKEN": "test-token"}):
            async with Client(mcp, elicitation_handler=confirm) as client:
                for invalid in (
                    {"title": "   "}, {"mission_id": 0}, {"checklist": "unknown"}, {"mandatory": "true"},
                ):
                    with self.assertRaises(ToolError):
                        await client.call_tool("create_task", {**args, **invalid})
                self.assertEqual(prompts, [])

                for result in (
                    ElicitResult(action="decline"),
                    ElicitResult(action="cancel"),
                    ElicitResult(action="accept", content={"value": False}),
                ):
                    choice = result
                    with self.assertRaisesRegex(ToolError, "annul"):
                        await client.call_tool("create_task", args)
                self.assertEqual(requests, [])

                choice = ElicitResult(action="accept", content={"value": True})
                result = await client.call_tool("create_task", args)
                self.assertEqual(result.data, {"id": 81})
                self.assertEqual(len(requests), 1)
                self.assertEqual(requests[0].method, "POST")
                self.assertEqual(requests[0].url.path, "/api/v1/tasks")
                self.assertEqual(requests[0].headers["Authorization"], "Bearer test-token")
                self.assertEqual(json.loads(requests[0].content), {**args, "title": "Verify radio"})
                self.assertIn("Verify radio", prompts[-1])
                self.assertIn("mission 1", prompts[-1])

                for response_status in (401, 403):
                    with self.assertRaisesRegex(ToolError, f"HTTP {response_status}"):
                        await client.call_tool("create_task", args)

    async def test_missing_token_or_confirmation_handler_prevents_post(self):
        def reject_request(_request):
            self.fail("An unconfirmed request reached the API")

        factory = partial(httpx.AsyncClient, transport=httpx.MockTransport(reject_request))
        args = {"mission_id": 1, "title": "Verify radio"}
        with patch("server.httpx.AsyncClient", factory):
            with patch.dict("os.environ", {"NG_API_TOKEN": ""}):
                async with Client(mcp) as client:
                    with self.assertRaisesRegex(ToolError, "NG_API_TOKEN"):
                        await client.call_tool("create_task", args)
            with patch.dict("os.environ", {"NG_API_TOKEN": "test-token"}):
                async with Client(mcp) as client:
                    with self.assertRaises(ToolError):
                        await client.call_tool("create_task", args)
