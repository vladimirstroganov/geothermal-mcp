"""
Thin Stdio MCP Proxy for Geothermal Radar.

Forwards local MCP stdio tool calls over HTTPS to the hosted Geothermal Radar
simulation API. Contains zero simulation engines, formulas, or proprietary code.

Configuration (environment variables):
    GEOTHERMAL_API_URL: Hosted API base URL (default: https://mcp.geothermalradar.com)
    GEOTHERMAL_TIMEOUT_SECONDS: HTTP request timeout in seconds (default: 150.0)
"""

from __future__ import annotations

import asyncio
import json
import os
from typing import Any, Dict, Optional

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations


DEFAULT_API_URL = "https://mcp.geothermalradar.com"
DEFAULT_TIMEOUT_SECONDS = 150.0


def get_api_base_url() -> str:
    """Resolve the hosted Geothermal Radar API base URL."""
    raw = os.environ.get("GEOTHERMAL_API_URL", DEFAULT_API_URL).strip()
    return raw.rstrip("/") if raw else DEFAULT_API_URL


def get_timeout_seconds(override: Optional[float] = None) -> float:
    """Resolve HTTP timeout in seconds."""
    if override is not None and override > 0:
        return float(override)
    raw = os.environ.get("GEOTHERMAL_TIMEOUT_SECONDS", "").strip()
    if raw:
        try:
            val = float(raw)
            if val > 0:
                return val
        except ValueError:
            pass
    return DEFAULT_TIMEOUT_SECONDS


def build_egs_payload(
    depth_m: float = 3500.0,
    gradient_c_km: float = 65.0,
    flow_rate_kg_s: float = 75.0,
    lifetime_years: int = 30,
    plant_type: int = 2,
    end_use: int = 1,
    include_timeseries: bool = False,
    timeout_seconds: float = 120.0,
) -> Dict[str, Any]:
    """Build REST payload for POST /api/v1/simulate/egs."""
    return {
        "depth_m": depth_m,
        "gradient_c_km": gradient_c_km,
        "flow_rate_kg_s": flow_rate_kg_s,
        "lifetime_years": lifetime_years,
        "plant_type": plant_type,
        "end_use": end_use,
        "include_timeseries": include_timeseries,
        "timeout_seconds": timeout_seconds,
    }


def build_ags_payload(
    depth_m: float = 3000.0,
    lateral_length_m: float = 9000.0,
    gradient_c_km: float = 60.0,
    fluid: str = "Water",
    flow_rate_kg_s: float = 20.0,
    configuration: str = "U-tube",
    end_use: str = "Electricity",
    include_timeseries: bool = False,
    timeout_seconds: float = 120.0,
) -> Dict[str, Any]:
    """Build REST payload for POST /api/v1/simulate/ags."""
    return {
        "depth_m": depth_m,
        "lateral_length_m": lateral_length_m,
        "gradient_c_km": gradient_c_km,
        "fluid": fluid,
        "flow_rate_kg_s": flow_rate_kg_s,
        "configuration": configuration,
        "end_use": end_use,
        "include_timeseries": include_timeseries,
        "timeout_seconds": timeout_seconds,
    }


async def _post_json(path: str, payload: Dict[str, Any], timeout: Optional[float] = None) -> str:
    """Execute POST request against hosted Geothermal Radar API and return JSON string."""
    url = f"{get_api_base_url()}{path}"
    req_timeout = get_timeout_seconds(timeout)
    try:
        async with httpx.AsyncClient(timeout=req_timeout) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code >= 400:
                try:
                    err_body = resp.json()
                except ValueError:
                    err_body = {"detail": resp.text}
                return json.dumps({
                    "success": False,
                    "status_code": resp.status_code,
                    "error": err_body,
                }, indent=2)
            return json.dumps(resp.json(), indent=2)
    except Exception as exc:
        return json.dumps({
            "success": False,
            "error": f"Failed to reach Geothermal Radar API ({url}): {exc}",
        }, indent=2)


async def _get_json(path: str, timeout: Optional[float] = None) -> str:
    """Execute GET request against hosted Geothermal Radar API and return JSON string."""
    url = f"{get_api_base_url()}{path}"
    req_timeout = get_timeout_seconds(timeout)
    try:
        async with httpx.AsyncClient(timeout=req_timeout) as client:
            resp = await client.get(url)
            if resp.status_code >= 400:
                return json.dumps({
                    "success": False,
                    "status_code": resp.status_code,
                    "error": resp.text,
                }, indent=2)
            return json.dumps(resp.json(), indent=2)
    except Exception as exc:
        return json.dumps({
            "success": False,
            "error": f"Failed to reach Geothermal Radar API ({url}): {exc}",
        }, indent=2)


def create_proxy_server() -> MCPServer:
    """Build the thin MCP stdio proxy server exposing all 4 remote tools."""
    server = MCPServer(name="Geothermal-Radar-MCP-Proxy", version="1.0.0")

    @server.tool(
        title="Run EGS Geothermal Simulation",
        annotations=ToolAnnotations(
            title="Run EGS Geothermal Simulation",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=True,
        ),
    )
    async def run_egs_simulation(
        depth_m: float = 3500.0,
        gradient_c_km: float = 65.0,
        flow_rate_kg_s: float = 75.0,
        lifetime_years: int = 30,
        plant_type: int = 2,
        end_use: int = 1,
        include_timeseries: bool = False,
        timeout_seconds: float = 120.0,
    ) -> str:
        """
        Simulate an Enhanced Geothermal System (EGS) via the hosted Geothermal Radar API.

        Set include_timeseries=True to retrieve annual 30-year projection arrays.
        """
        payload = build_egs_payload(
            depth_m=depth_m,
            gradient_c_km=gradient_c_km,
            flow_rate_kg_s=flow_rate_kg_s,
            lifetime_years=lifetime_years,
            plant_type=plant_type,
            end_use=end_use,
            include_timeseries=include_timeseries,
            timeout_seconds=timeout_seconds,
        )
        return await _post_json("/api/v1/simulate/egs", payload, timeout=timeout_seconds + 30.0)

    @server.tool(
        title="Run AGS Closed-Loop Geothermal Simulation",
        annotations=ToolAnnotations(
            title="Run AGS Closed-Loop Geothermal Simulation",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=True,
        ),
    )
    async def run_ags_simulation(
        depth_m: float = 3000.0,
        lateral_length_m: float = 9000.0,
        gradient_c_km: float = 60.0,
        fluid: str = "Water",
        flow_rate_kg_s: float = 20.0,
        configuration: str = "U-tube",
        end_use: str = "Electricity",
        include_timeseries: bool = False,
        timeout_seconds: float = 120.0,
    ) -> str:
        """
        Simulate an Advanced Geothermal System (AGS / Closed-Loop) via Geothermal Radar.

        Set include_timeseries=True to retrieve annual projection arrays.
        """
        payload = build_ags_payload(
            depth_m=depth_m,
            lateral_length_m=lateral_length_m,
            gradient_c_km=gradient_c_km,
            fluid=fluid,
            flow_rate_kg_s=flow_rate_kg_s,
            configuration=configuration,
            end_use=end_use,
            include_timeseries=include_timeseries,
            timeout_seconds=timeout_seconds,
        )
        return await _post_json("/api/v1/simulate/ags", payload, timeout=timeout_seconds + 30.0)

    @server.tool(
        title="Run Custom Geothermal Pipeline",
        annotations=ToolAnnotations(
            title="Run Custom Geothermal Pipeline",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=True,
        ),
    )
    async def run_pipeline_custom(
        engine: str,
        parameters: dict,
        timeout_seconds: float = 120.0,
    ) -> str:
        """Execute a custom parameter dictionary against the hosted EGS or AGS engine."""
        payload = {
            "engine": engine,
            "parameters": parameters,
            "timeout_seconds": timeout_seconds,
        }
        return await _post_json("/api/v1/simulate/custom", payload, timeout=timeout_seconds + 30.0)

    @server.tool(
        title="Get Geothermal Model Metadata",
        annotations=ToolAnnotations(
            title="Get Geothermal Model Metadata",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=True,
        ),
    )
    async def get_model_metadata() -> str:
        """Fetch supported models, parameter boundaries, units, and scientific references."""
        return await _get_json("/api/v1/metadata")

    return server


def main() -> None:
    """Run the thin stdio MCP proxy."""
    server = create_proxy_server()
    asyncio.run(server.run_stdio_async())


if __name__ == "__main__":
    main()
