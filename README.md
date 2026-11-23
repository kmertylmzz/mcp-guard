# mcp-guard

A guardrail proxy for MCP servers. It sits between a coding agent and the
MCP servers it uses: the agent only sees the tools it is allowed to call,
every call is logged, and secrets are kept out of the model's context.

**Status:** in progress.

## Roadmap

- [x] Minimal MCP server over stdio
- [x] Pass-through proxy
- [x] Tool allowlist
- [ ] Audit log
- [ ] Secret redaction
- [ ] Postgres-backed audit log
- [ ] Package and publish