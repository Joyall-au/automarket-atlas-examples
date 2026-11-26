#!/usr/bin/env python3
"""Run a free AutoMarket Atlas REST coverage check and sandbox example."""
import argparse
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4


def request(base, path, headers, data=None):
    request_headers = {"Accept": "application/json", **headers}
    body = json.dumps(data).encode() if data is not None else None
    if body is not None:
        request_headers["Content-Type"] = "application/json"
    with urlopen(Request(base + path, data=body, headers=request_headers), timeout=15) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--country", default="US", help="ISO market code, for example US, GB or DE")
    parser.add_argument("--source", help="Atlas study attribution from the quickstart link")
    parser.add_argument("--trial", action="store_true", help="Use one live guest request or signup valuation")
    parser.add_argument("--request-id", help="Reuse for retries of the same authenticated trial")
    parser.add_argument("--base-url", default="https://automarketatlas.com")
    args = parser.parse_args()
    base, country = args.base_url.rstrip("/"), args.country.upper()
    headers = {"X-Atlas-Source": args.source} if args.source else {}
    markets = request(base, "/v1/markets", headers)["markets"]
    market = next((item for item in markets if item["code"] == country), None)
    if not market or not market["example"]:
        parser.error(f"No API valuation example is currently available for {country}. See /v1/markets.")
    vehicle = {"country": country, **{name: market["example"][name] for name in ("make", "model", "year")}}
    coverage = request(base, "/v1/market/availability?" + urlencode(vehicle), headers)
    sandbox_market = country if country in {"US", "GB", "DE"} else "US"
    output = {
        "vehicle": vehicle, "coverage": coverage, "sandbox_market": sandbox_market,
        "sandbox_example": request(base, "/v1/sandbox/valuation?" + urlencode({"market": sandbox_market}), headers),
    }
    if args.trial and coverage["status"] == "valuation_available":
        limits = {"Max-Charge-Cents": "0"}
        if key := os.environ.get("ATLAS_API_KEY"):
            limits.update({"Authorization": "Bearer " + key, "Idempotency-Key": args.request_id or str(uuid4())})
        output["live_trial"] = request(base, "/v1/market/valuation", headers | limits, vehicle)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        try:
            detail = json.load(error).get("error", {})
        except (ValueError, AttributeError):
            detail = {}
        print(json.dumps({"status": error.code, "error": detail}, indent=2), file=sys.stderr)
        sys.exit(1)
    except (URLError, TimeoutError) as error:
        sys.exit(f"Atlas connection failed: {error}")
