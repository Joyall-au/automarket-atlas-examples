# AutoMarket Atlas API examples

AutoMarket Atlas provides used-car asking-price benchmarks, coverage checks and comparable-listing valuations by market. These examples use the public REST API and the remote MCP server.

## Compare a 2022 RAM 1500 across the US and Canada

The November 26, 2026 study compared both markets at a 75,000 km target using a matching range of 56,250–93,750 km. The converted US median was US$4,650.58 higher across 4,644 US and 1,255 Canadian listings. The USD conversion uses the European Central Bank reference rate dated November 25, 2026.

Run the benchmark with Python 3.9 or newer.

```sh
python3 atlas_pickup_comparison.py
```

The default run reads the dated study data and checks current coverage in both markets. It uses no API key and does not spend credits. An optional live comparison uses the account’s prepaid balance with a caller-supplied spending limit.

- [Published benchmark and downloadable data](https://automarketatlas.com/research/us-canada-2022-ram-1500-prices-by-mileage-november-2026)
- [Results methodology](https://automarketatlas.com/methodology)
- [Current market coverage](https://automarketatlas.com/v1/markets)

## Run a REST or MCP example

```sh
python3 atlas_rest.py --country DE --source github
python3 atlas_mcp.py --country DE --source github
```

Import `AutoMarket-Atlas.postman_collection.json` to try the free requests in Postman. The collection includes live coverage checks, pricing, market trends and a deterministic sandbox example.

The remote MCP endpoint is `https://automarketatlas.com/mcp`. It supports Streamable HTTP. Atlas returns market data in its listing currency and bills qualifying paid requests in US dollars.

- [REST and MCP quickstart](https://automarketatlas.com/for-agents?source=github)
- [OpenAPI specification](https://automarketatlas.com/openapi.json)
- [Official MCP Registry listing](https://registry.modelcontextprotocol.io/?q=com.automarketatlas%2Fvehicle-data)

Use these published examples with the [AutoMarket Atlas terms](https://automarketatlas.com/terms). Use your own API key only for the optional authenticated examples.
