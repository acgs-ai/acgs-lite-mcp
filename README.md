# acgs-lite-mcp

<!-- mcp-name: io.github.acgs-ai/acgs-lite -->

A small launcher package for the [acgs-lite](https://github.com/acgs-ai/acgs-lite)
governance MCP server. It depends on `acgs-lite[mcp]` and installs one command,
`acgs-lite-mcp`, which runs the server over stdio. That lets `uvx acgs-lite-mcp`
start the server without a separate install step.

The server code lives in acgs-lite (`acgs_lite.integrations.mcp_server`). This
package only parses arguments and calls `run_mcp_server`.

## Usage

```bash
# Built-in default rules
uvx acgs-lite-mcp

# Your own constitution (YAML)
uvx acgs-lite-mcp --constitution /path/to/rules.yaml
```

Or install it into an environment:

```bash
pip install acgs-lite-mcp
acgs-lite-mcp --constitution /path/to/rules.yaml
```

Options:

- `--constitution PATH`: YAML constitution loaded with `Constitution.from_yaml`.
  If omitted, the acgs-lite built-in rules are used. A file that is missing,
  unreadable, not valid YAML, or not a valid constitution (for example a rule
  without an `id`, or a top level that is not a mapping) exits with status 2 and
  a one-line message on stderr.
- `--version`, `--help`

The server speaks MCP over stdin/stdout, so nothing else is written to stdout.

## Client configuration example

For a client that reads an `mcpServers` JSON config (for example Claude Desktop's
`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "acgs-governance": {
      "command": "uvx",
      "args": ["acgs-lite-mcp", "--constitution", "/path/to/rules.yaml"]
    }
  }
}
```

## Tools

The tool list is defined by acgs-lite, not by this package. See the acgs-lite MCP
documentation for the tools the server exposes (for example `validate_action`,
`check_compliance`, `get_constitution`, `get_audit_log`).

## License

Apache-2.0. See `LICENSE`.
