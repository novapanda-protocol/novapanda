import asyncio
import json
import os
import subprocess
import sys

import pytest

from demo.ai_record import serve
from novapanda.node import create_app
from tests.test_record_only import event


def test_cli_and_mcp(tmp_path):
    mcp = pytest.importorskip("mcp")
    from mcp.client.stdio import stdio_client

    with serve(create_app()) as url:
        env = dict(os.environ, NOVAPANDA_RECORD_KEY=str(tmp_path / "id.key"), NOVAPANDA_RECORD_URL=url)

        def cli(*args, payload=None):
            raw = subprocess.check_output([sys.executable, "-m", "novapanda.record_cli", *args],
                                          input=json.dumps(payload).encode(), env=env, timeout=20)
            return json.loads(raw)

        assert cli("init")["agent_id"] == cli("whoami")["agent_id"]
        fields = event("robot-B")
        original = cli("create", "-", payload=fields)
        assert cli("get", original["record_id"]) == original
        assert cli("verify", "-", payload=original)["signature_valid"]

        async def exercise():
            config = mcp.StdioServerParameters(command=sys.executable,
                                                args=["-m", "novapanda.record_mcp"], env=env)
            async with stdio_client(config) as (reader, writer):
                async with mcp.ClientSession(reader, writer) as client:
                    await client.initialize()
                    names = {tool.name for tool in (await client.list_tools()).tools}
                    assert names == {"record_exchange", "get_record", "verify_record"}

                    async def call(tool, **args):
                        result = await client.call_tool(tool, args)
                        assert not result.isError, result.content
                        return json.loads(result.content[0].text)

                    doc = await call("record_exchange", event=fields)
                    assert doc == original
                    assert await call("get_record", record_id=doc["record_id"]) == doc
                    assert (await call("verify_record", record=doc))["signature_valid"]
                    doc["claim"]["event"]["received"] = "different"
                    assert not (await call("verify_record", record=doc))["signature_valid"]

        asyncio.run(asyncio.wait_for(exercise(), 30))
