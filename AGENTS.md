# AGENTS.md

Guidance for contributors and coding agents working on Nadlan-MCP.

## Project

Nadlan-MCP is a Python MCP server and library for retrieving Israeli real-estate
transaction data from the public Govmap API. It is not affiliated with Govmap
and does not require an API key.

- Runtime: Python 3.10+
- MCP SDK: `mcp` (the server uses `mcp.server.fastmcp.FastMCP`)
- Models: Pydantic v2
- Entry points:
  - `python run_fastmcp_server.py` for local stdio MCP clients
  - `python run_http_server.py` for the Streamable HTTP server

Do not add the separate `fastmcp` package: the project uses the FastMCP class
provided by the official `mcp` SDK.

## Setup and verification

On Windows, use the checked-out virtual environment:

```powershell
python -m venv venv
venv\Scripts\python -m pip install -e ".[dev]"

venv\Scripts\ruff format --check .
venv\Scripts\ruff check .
venv\Scripts\pytest tests -m "not integration and not api_health" -q
```

The local test suite must not call the live Govmap service. Integration tests
are explicitly marked `integration`; API health checks are marked `api_health`
and require network access. Run them separately and only when a live API check
is intentional:

```powershell
venv\Scripts\pytest tests -m integration -q
venv\Scripts\pytest tests\api_health -m api_health -q
```

Before committing code, run `ruff format .`, `ruff check . --fix`, and the
local test command above. Preserve unrelated worktree changes.

## Architecture

- `nadlan_mcp/fastmcp_server.py`: MCP tool definitions and response formatting.
- `nadlan_mcp/govmap/client.py`: Govmap HTTP client, retries, rate limiting,
  polygon selection, local filtering, and Pydantic parsing.
- `nadlan_mcp/govmap/models.py`: Pydantic models. Client methods return models,
  not API dictionaries.
- `nadlan_mcp/govmap/filters.py`, `statistics.py`, `market_analysis.py`, and
  `outlier_detection.py`: filtering and analysis helpers.
- `nadlan_mcp/config.py`: `GovmapConfig` and environment-driven settings.
- `tests/`: mock-based unit tests; `tests/e2e/` and `tests/api_health/` call
  external services.

Use model attributes such as `deal.deal_amount` and `deal.asset_area`. Serialize
with `model_dump()` only at an API or MCP response boundary.

## MCP surface

Ten tools are implemented. Seven are enabled by default:

- `autocomplete_address`
- `find_recent_deals_for_address`
- `get_neighborhood_deals`
- `analyze_market_trends`
- `compare_addresses`
- `get_valuation_comparables`
- `get_deal_statistics`

`get_deals_by_radius`, `get_street_deals`, and `get_market_activity_metrics`
are disabled by default. Enable them only via the corresponding `TOOL_*_ENABLED`
environment variables in `GovmapConfig` after considering the extra raw API
surface they expose.

For Hermes, use `hermes.example.yaml`. It starts the stdio server and exposes
only the seven high-level tools above. A separate Hermes skill is optional
guidance, not a replacement for this MCP server.

## Govmap behavior and data quality

- Treat Govmap as an external, public, synchronous service: respect rate limits
  and surface upstream failures instead of silently returning fabricated data.
- The public Govmap detail endpoint currently returns an error when a
  server-side `deal_type` filter is sent. The client deliberately omits that
  upstream filter and reports that it was not applied; never claim a deal-type
  filter was enforced when it was not.
- Address matching and polygon selection are data-dependent. Prefer exact
  building results, then street, then neighborhood results, and preserve the
  match metadata in the response.
- Dates and result limits are filtered and sorted locally where Govmap does not
  reliably support the requested query parameters.
- Outlier filtering improves descriptive statistics but must remain transparent:
  preserve the raw data and report filtering behavior.

The MCP provides retrieval, validation, filtering, and statistics. Do not add
valuation predictions or investment recommendations to the server layer; leave
interpretation to the calling agent.

## Security and release hygiene

- Never commit credentials, authentication headers, local `.env` values, or
  personal paths.
- Use absolute paths in local MCP-client configuration, but keep example files
  generic.
- Docker runs the HTTP server as a non-root user. Keep that property when
  changing the image.
- Update `README.md`, `DEPLOYMENT.md`, and relevant tests when changing the MCP
  tool surface, dependencies, or configuration defaults.
- When publishing, stage only the intended files, inspect the staged diff, and
  push a dedicated branch with a draft PR unless instructed otherwise.
