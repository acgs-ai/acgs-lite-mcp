"""Entry point: ``acgs-lite-mcp [--constitution PATH]``.

Starts the acgs-lite governance MCP server over stdio. Stdout carries the MCP
protocol, so every diagnostic from this module goes to stderr.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

import yaml
from acgs_lite.constitution import Constitution
from acgs_lite.integrations import mcp_server

from acgs_lite_mcp import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="acgs-lite-mcp",
        description="Run the acgs-lite governance MCP server over stdio.",
    )
    parser.add_argument(
        "--constitution",
        metavar="PATH",
        help="YAML constitution file to enforce. Defaults to the acgs-lite built-in rules.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _describe(exc: BaseException) -> str:
    """One-line description of a constitution load error."""
    if isinstance(exc, KeyError) and exc.args:
        return f"missing required key {exc.args[0]!r}"
    return " ".join(str(exc).split()) or type(exc).__name__


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    constitution: Constitution | None = None
    if args.constitution:
        try:
            constitution = Constitution.from_yaml(args.constitution)
        # Malformed input surfaces as: OSError (missing/unreadable path), YAMLError
        # (bad syntax), ValueError incl. pydantic ValidationError (wrong shape or
        # value), KeyError (rule missing 'id'/'text'), TypeError (field of wrong type).
        except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
            print(f"acgs-lite-mcp: cannot load constitution: {_describe(exc)}", file=sys.stderr)
            return 2

    mcp_server.run_mcp_server(constitution)
    return 0


if __name__ == "__main__":
    sys.exit(main())
