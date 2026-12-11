# MCP Skill Sensitivity

Stdio MCP tools for routing user intent to a separately configured Hermes skill engine.

## Current readiness

**Not standalone yet.** The source server expects an engine module exporting
`SENSITIVITY_TIERS`, `route_skills(command, threshold=..., max_results=...)`, and
`get_sensitivity_stats()`. The available host engine is only a CLI launcher and
exports none of these. It is intentionally not bundled: publishing host inventories
or pretending that launcher implements the API would be misleading.

## Setup

Use Python 3.11+ and an isolated virtual environment. Install an MCP SDK providing
`mcp.server.mcpserver.MCPServer` and `run_stdio_async` (the inspected environment
reports `mcp` version 2.0.0). Other SDK layouts, including FastMCP-only packages,
are not drop-in replacements; a reproducible clean dependency install has not
been verified. No dependency version is presented as a tested public release.

Provide a reviewed `skill_sensitivity_engine.py` with the API above in a separate
directory, then launch:

```sh
SKILL_SENSITIVITY_ENGINE_DIR=/path/to/reviewed-engine python server.py
```

The module search defaults to this checkout. The inventory and all engine data
remain user-supplied; no host skill inventory, operational cache, credentials or
license is included. The MCP tools return matching skills and category counts;
inspect your engine and returned descriptions before sharing results.

## Verification limits

A synthetic engine is used only for isolated stdio protocol checks. It does not
validate real skill routing. Release requires a working reviewed engine and a
clean dependency installation. No external targets are scanned.
