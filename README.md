# mcp-guard

A guardrail proxy for MCP servers.

It sits between a coding agent and the MCP servers it uses. The agent only sees
the tools it is allowed to call, and calls to anything else are rejected before
they reach the server.

## The problem

An MCP server exposes every tool it has. If you attach a filesystem server
because you want the agent to read files, the agent also gets `write_file`,
`edit_file` and `move_file`. Client-side permission settings help, but they live
inside one client and they work by asking at call time — the agent still knows
the tool is there and can keep trying.

mcp-guard enforces the limit outside the client, by removing the tools from the
list the agent ever sees.

## How it works

```
  agent  ──→  mcp-guard  ──→  downstream MCP server
               (server)      (client)
```

mcp-guard speaks the MCP protocol on both sides. To the agent it is a server; to
the downstream server it is a client. Two protocol methods are intercepted:

- `tools/list` — the downstream tool list is filtered to the allowlist
- `tools/call` — a call to a tool outside the allowlist is rejected and never
  forwarded

## Install

```bash
git clone https://github.com/kmertylmzz/mcp-guard
cd mcp-guard
uv sync
cp config.example.toml config.toml
```

`config.toml` holds your own settings and is not tracked by git.

## Configure

```toml
[servers.guard]
command = "npx"
args = ["-y", "@modelcontextprotocol/server-filesystem", "{home}/mcp-sandbox"]
allowed_tools = ["read_text_file", "list_directory"]
```

`command` and `args` are the downstream server, exactly as you would type them in
a shell. `allowed_tools` is the policy: every tool name is listed in full.

Three placeholders keep the file free of machine-specific paths:

```
  {python}   the running interpreter
  {root}     the project directory
  {home}     the user's home directory
```

The shipped example points at the toy server in this repository, so it runs
immediately after cloning. A filesystem server example is included as a comment.

## Run

Register the proxy with your MCP client instead of the downstream server:

```bash
claude mcp add guard -- uv run --directory /path/to/mcp-guard python src/mcp_guard/proxy.py
```

## Verified against a real server

Pointed at the official filesystem server
(`@modelcontextprotocol/server-filesystem`), which exposes 16 tools, three of
which modify files irreversibly:

```
  tools/list            16 tools  →  2 tools
  list_directory        allowed, returns the directory listing
  write_file            rejected, is_error = true, the file is never created
```

No code changed between the toy server used in development and this one. Only
the config changed.

## Design decisions

**Allowlist, not denylist.** Default deny. When a downstream server is upgraded
and gains a new tool, a denylist would expose it automatically. An allowlist
keeps it out until someone adds it on purpose.

**No wildcards.** `fs_*` would let a future `fs_delete_all` through. Tool names
are listed in full, one by one.

**Remove, don't refuse.** The first line of defence is the tool list. A tool the
agent never sees cannot be argued into being called. Refusing at call time is the
second line, for clients that call without listing first.

**Tool error, not protocol error.** A rejected call returns a normal result with
`isError: true`. The request itself was well formed; only its outcome is a
refusal. A protocol error would mean the message was invalid, which it was not.

**The rejection message does not confirm what exists.** It names the tool the
caller asked for, because the caller already sent that name, but it does not say
whether the tool exists downstream. Different answers for "missing" and "blocked"
would let a caller map the downstream server by probing names.

**Tool annotations are advice, not policy.** MCP tools may declare `readOnlyHint`
and `destructiveHint`. These are declared by the server itself and nothing
verifies them, so a policy built on them would mean trusting the thing being
guarded. They help when writing the allowlist; they decide nothing at run time.

## Status

- [x] Minimal MCP server over stdio
- [x] Pass-through proxy
- [x] Tool allowlist
- [x] Verified against the official filesystem server
- [ ] Audit log (in progress)
- [ ] Secret redaction
- [ ] Postgres-backed audit log
- [ ] Package and publish
