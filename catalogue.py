"""Read-only KYROX catalogue consistency check. Python 3.11+, MCP SDK 1.x."""
import argparse
import asyncio
from decimal import Decimal
import json
import math
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

NAMES = ("list_stocks", "get_stock_info")
LIMIT = 100


class CheckError(Exception):
    pass


def read_values(result):
    """Handle SDK structured data, wrapped lists and v0.1 text blocks."""
    if result.isError:
        raise CheckError("Tool returned an MCP error.")
    data = getattr(result, "structuredContent", None)
    if isinstance(data, dict) and set(data) == {"result"}:
        data = data["result"]
    if data is None:
        data = []
        for part in result.content:
            if part.type != "text":
                raise CheckError("Expected JSON content.")
            obj = json.loads(part.text)
            data.extend(obj if isinstance(obj, list) else [obj])
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or any(not isinstance(x, dict) or "error" in x for x in data):
        raise CheckError("Unusable catalogue response.")
    return data


def select_local(tools):
    for name in NAMES:
        found = [v for v in tools if v.name == name]
        if len(found) != 1:
            raise CheckError("Expected both catalogue methods once.")
        tool = found[0]
        a = tool.annotations
        if not a or a.readOnlyHint is not True or a.openWorldHint is not False or a.destructiveHint is not False:
            raise CheckError("Expected read-only, local tool annotations.")
        schema = tool.inputSchema
        expected = {"ticker"} if name == NAMES[1] else set()
        if schema.get("type") != "object" or set(schema.get("required", [])) != expected:
            raise CheckError("Unexpected tool schema.")


def summaries(items):
    if not 1 <= len(items) <= LIMIT:
        raise CheckError("Expected 1 to 100 catalogue items.")
    seen = set()
    for item in items:
        ticker = item.get("ticker")
        if not isinstance(ticker, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9.-]{0,23}", ticker):
            raise CheckError("Bad fixture ticker.")
        if ticker.casefold() in seen:
            raise CheckError("Repeated ticker.")
        seen.add(ticker.casefold())
        name = item.get("name")
        if not isinstance(name, str) or not name.strip() or len(name) > 80 or not name.isprintable():
            raise CheckError("Bad fixture label.")
        if not number(item.get("reference_value")):
            raise CheckError("Invalid mock value.")


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def compare(item, detail):
    wrong = []
    if item["ticker"] != detail.get("ticker"):
        wrong.append("ticker")
    if item["name"] != detail.get("stock"):
        wrong.append("name")
    value = detail.get("reference_value")
    if not number(value) or Decimal(str(value)) != Decimal(str(item["reference_value"])):
        wrong.append("reference_value")
    return wrong


async def check(folder, emit, pace=0):
    folder = Path(folder).resolve()
    target = folder / "server.py"
    if not target.is_file():
        raise CheckError("Choose a local KYROX checkout containing server.py.")
    emit({"event": "start"})
    with TemporaryDirectory(prefix="catalogue-check-") as tmp, open(os.devnull, "w") as quiet:
        spec = StdioServerParameters(
            command=sys.executable, args=["-E", "-s", "-B", "-X", "utf8", str(target)],
            cwd=str(folder), env={"KYROX_LOG_DIR": tmp, "PYTHON_DOTENV_DISABLED": "1"},
        )
        async with stdio_client(spec, errlog=quiet) as (reader, writer):
            async with ClientSession(reader, writer) as client:
                ready = await client.initialize()
                info = ready.serverInfo
                if info.name != "KYROX" or info.version != "0.1.0":
                    raise CheckError("Expected KYROX 0.1.0.")
                emit({"event": "ready", "version": info.version})
                if pace:
                    await asyncio.sleep(pace)
                tools = []
                cursor = None
                for _ in range(10):
                    page = await client.list_tools(cursor=cursor)
                    tools.extend(page.tools)
                    cursor = page.nextCursor
                    if not cursor:
                        break
                else:
                    raise CheckError("Tool list exceeded the page limit.")
                select_local(tools)
                emit({"event": "tools", "total": len(tools), "selected": list(NAMES)})
                if pace:
                    await asyncio.sleep(pace)
                emit({"event": "invoke", "method": NAMES[0]})
                items = read_values(await client.call_tool(NAMES[0], {}))
                summaries(items)
                emit({"event": "rows", "items": [
                    {k: v[k] for k in ("ticker", "name", "reference_value")} for v in items
                ]})
                differences = 0
                for item in items:
                    if pace:
                        await asyncio.sleep(pace)
                    key = item["ticker"].lower()
                    emit({"event": "invoke", "method": NAMES[1], "query": key})
                    details = read_values(await client.call_tool(NAMES[1], {"ticker": key}))
                    if len(details) != 1:
                        raise CheckError("Expected one record per ticker.")
                    failed = compare(item, details[0])
                    differences += int(bool(failed))
                    emit({"event": "result", "ticker": item["ticker"], "different": failed})
    emit({"event": "end", "total": len(items), "different": differences})
    return int(differences > 0)


async def run(path, emit, pace=0):
    try:
        async with asyncio.timeout(90 + pace * (LIMIT + 4)):
            return await check(path, emit, pace)
    except Exception as exc:
        # Never echo untrusted payloads, local paths or upstream exception text.
        while isinstance(exc, ExceptionGroup) and exc.exceptions:
            exc = exc.exceptions[0]
        msg = str(exc) if isinstance(exc, CheckError) else "Check server, environment and fixture format."
        emit({"event": "error", "message": msg})
        return 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory of a trusted KYROX v0.1.0 checkout")
    args = parser.parse_args()
    def output(item):
        print(json.dumps(item, allow_nan=False), flush=True)
    sys.exit(asyncio.run(run(args.folder, output)))
