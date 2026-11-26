#!/usr/bin/env python3
"""Connect to AutoMarket Atlas over Streamable HTTP using only Python's standard library."""
import argparse
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4


class AtlasMCP:
    def __init__(self, endpoint, source):
        self.endpoint = endpoint
        self.headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if source:
            self.headers["X-Atlas-Source"] = source
        self.request_number = 0

    def send(self, method, params=None, *, notification=False):
        message = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        if not notification:
            self.request_number += 1
            message["id"] = self.request_number
        request = Request(self.endpoint, data=json.dumps(message).encode(), headers=self.headers)
        with urlopen(request, timeout=15) as response:
            if session := response.headers.get("Mcp-Session-Id"):
                self.headers["Mcp-Session-Id"] = session
            if notification:
                return None
            reply = json.load(response)
        if reply.get("error"):
            raise RuntimeError(json.dumps(reply["error"], ensure_ascii=False))
        if reply.get("id") != self.request_number:
            raise RuntimeError("The server returned an unexpected JSON-RPC response ID.")
        return reply["result"]

    def initialize(self):
        result = self.send("initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "atlas-mcp-quickstart", "version": "1.0.0"},
        })
        self.headers["MCP-Protocol-Version"] = result["protocolVersion"]
        self.send("notifications/initialized", notification=True)
        return result["serverInfo"]

    def call(self, tool, arguments=None):
        result = self.send("tools/call", {"name": tool, "arguments": arguments or {}})
        content = result.get("structuredContent")
        if content is None:
            content = json.loads(result["content"][0]["text"])
        if result.get("isError"):
            raise RuntimeError(json.dumps(content, ensure_ascii=False))
        return content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--country", default="US", help="ISO market code, for example US, GB or DE")
    parser.add_argument("--source", help="Atlas study attribution from the quickstart link")
    parser.add_argument("--trial", action="store_true", help="Use one live guest request or signup valuation")
    parser.add_argument("--request-id", help="Reuse for retries of the same authenticated trial")
    parser.add_argument("--base-url", default="https://automarketatlas.com")
    args = parser.parse_args()
    client = AtlasMCP(args.base_url.rstrip("/") + "/mcp", args.source)
    server = client.initialize()
    tools = client.send("tools/list")["tools"]
    markets = client.call("list_markets")["markets"]
    country = args.country.upper()
    market = next((item for item in markets if item["code"] == country), None)
    if market is None:
        parser.error(f"Market {country} is absent. Use a country returned by list_markets.")
    output = {"server": server, "tools": [tool["name"] for tool in tools], "market": market}
    if market["example"]:
        vehicle = {name: market["example"][name] for name in ("make", "model", "year")}
        output["vehicle_matches"] = client.call("find_vehicles", {
            "country": country, "query": vehicle["make"] + " " + vehicle["model"],
        })["vehicles"][:5]
        if args.trial:
            if key := os.environ.get("ATLAS_API_KEY"):
                client.headers["Authorization"] = "Bearer " + key
            output["live_trial"] = client.call("estimate_vehicle", {
                "country": country, **vehicle, "max_charge_cents": 0,
                "request_id": args.request_id or str(uuid4()),
            })
    if "trends" in market["capabilities"]:
        output["recent_market_weeks"] = client.call("market_trends", {"country": country})["points"][-3:]
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        sys.exit(f"MCP HTTP request returned {error.code}. Check the endpoint and credentials.")
    except (URLError, TimeoutError, RuntimeError) as error:
        sys.exit(str(error))
