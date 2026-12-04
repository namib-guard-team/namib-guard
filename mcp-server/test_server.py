import asyncio
import sys
import unittest
from pathlib import Path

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
