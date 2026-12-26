# Geothermal Radar MCP Server

Connect AI assistants and engineering agents directly to physics-based geothermal techno-economic simulations operated by **Geothermal Radar**.

Instead of letting an LLM guess temperatures, drilling costs, or LCOE, this server executes validated subsurface and power-plant models in the cloud and returns structured KPIs plus optional **30-year annual projection profiles**.

> **Note:** This public repository contains **only** the MCP manifests, documentation, and a lightweight `proxy_stdio.py` client wrapper. The underlying simulation engines and backend code run on the hosted Geothermal Radar API at `https://mcp.geothermalradar.com`.

---

## Live Endpoints

- **MCP Streamable HTTP**: `https://mcp.geothermalradar.com/mcp`
- **MCP SSE**: `https://mcp.geothermalradar.com/sse`
- **MCP Auto-Discovery**: `https://mcp.geothermalradar.com/.well-known/mcp.json`
- **LLM Documentation (`llmstxt.org`)**: `https://mcp.geothermalradar.com/llms.txt`
- **Interactive REST API (Swagger UI)**: `https://mcp.geothermalradar.com/docs`
- **OpenAPI 3.1 Schema**: `https://mcp.geothermalradar.com/openapi.json`
- **Landing Page & Setup Guide**: `https://geothermalradar.com/mcp`

---

## Available Tools

| Tool | Engine | Purpose |
| :--- | :--- | :--- |
| `run_egs_simulation` | EGS (Enhanced Geothermal Systems) | Hydro-sheared fractured reservoir modeling: LCOE, MWe, MWth, CAPEX, OPEX, drawdown, and 30-year timeseries |
| `run_ags_simulation` | AGS (Closed-Loop Geothermal Systems) | Sealed U-tube or Coaxial boreholes using Water or sCO2, with optional 30-year annual profiles |
| `run_pipeline_custom` | EGS or AGS | Flexible parameter dictionary execution for advanced engineering studies |
| `get_model_metadata` | Catalog | Parameter ranges, physical units, defaults, and model references |

---

## Quick Setup (1-2 Clicks)

### Option 1: ChatGPT (Custom GPT / Actions)
Open the **Geothermal Radar Simulator** Custom GPT (or import `https://mcp.geothermalradar.com/openapi.json` into a Custom GPT Action) and start asking for geothermal calculations in plain text or voice.

### Option 2: Cursor / Windsurf / Streamable HTTP MCP Clients
Add the remote MCP server URL:
```json
{
  "mcpServers": {
    "geothermal-radar": {
      "url": "https://mcp.geothermalradar.com/mcp"
    }
  }
}
```

### Option 3: Claude Desktop (via `mcp-remote`)
Add to `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "geothermal-radar": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://mcp.geothermalradar.com/sse"]
    }
  }
}
```

### Option 4: Local Thin Stdio Proxy (`proxy_stdio.py`)
```bash
pip install -e .
python -m proxy_stdio
```
Environment variables:
- `GEOTHERMAL_API_URL` (default: `https://mcp.geothermalradar.com`)
- `GEOTHERMAL_TIMEOUT_SECONDS` (default: `150.0`)

---

## Example Prompts

- "Simulate an EGS geothermal power plant at 3,500 m depth, 65 C/km gradient, and 75 kg/s flow rate. Include the 30-year annual production forecast."
- "Compare a 3,500 m U-tube closed-loop AGS plant using Water vs sCO2 with a 9,000 m lateral at 60 C/km."
- "What are the valid parameter ranges and units for your geothermal simulation models?"

---

## Policies and Disclaimers

- **Privacy Policy**: `https://geothermalradar.com/privacy`
- **Terms of Use**: `https://geothermalradar.com/terms`
- Results are pre-feasibility engineering estimates and do not constitute investment or drilling authorization advice.
- License: MIT applies strictly to this public proxy wrapper and discovery manifests.
