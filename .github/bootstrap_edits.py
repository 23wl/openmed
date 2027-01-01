"""Finish the edits for files that were too large to upload."""

from __future__ import annotations

import pathlib
import subprocess

SRV = "openmed/mcp/server.py"
BRANCH = "feat/issue-5186-mcp-list-tools"

OLD1 = '''        help="Print the OpenMed package version and exit.",
    )
    return parser
'''
NEW1 = '''        help="Print the OpenMed package version and exit.",
    )
    parser.add_argument(
        "--list-tools",
        action="store_true",
        help="List the registered tools with their hints and exit without starting a server.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON when used with --list-tools.",
    )
    return parser
'''
OLD2 = "def main(argv: Optional[list[str]] = None) -> int:\n"
NEW2 = '''def _list_registered_tools(*, as_json: bool) -> int:
    tools = [
        {
            "name": spec.name,
            "title": spec.title,
            "version": spec.version,
            "hints": {
                "readOnlyHint": spec.read_only_hint,
                "destructiveHint": spec.destructive_hint,
                "idempotentHint": spec.idempotent_hint,
                "openWorldHint": spec.open_world_hint,
            },
        }
        for spec in TOOL_REGISTRY.latest_specs()
    ]
    if as_json:
        print(json.dumps({"tools": tools}, indent=2, sort_keys=True))
    else:
        for tool in tools:
            hints = tool["hints"]
            print(
                f"{tool['name']}\\t{tool['title']}\\t{tool['version']}\\t"
                f"readOnlyHint={str(hints['readOnlyHint']).lower()} "
                f"destructiveHint={str(hints['destructiveHint']).lower()} "
                f"idempotentHint={str(hints['idempotentHint']).lower()} "
                f"openWorldHint={str(hints['openWorldHint']).lower()}"
            )
    return 0


def main(argv: Optional[list[str]] = None) -> int:
'''
OLD3 = '''        print(openmed.__version__)
        return 0

    transport = args.transport
'''
NEW3 = '''        print(openmed.__version__)
        return 0

    if args.list_tools:
        return _list_registered_tools(as_json=args.json)

    transport = args.transport
'''

EDITS = [(OLD1, NEW1), (OLD2, NEW2), (OLD3, NEW3)]

for args in (
    ("git", "fetch", "origin"),
    ("git", "checkout", "-B", BRANCH, f"origin/{BRANCH}"),
):
    subprocess.run(args, check=True)

target = pathlib.Path(SRV)
text = target.read_text(encoding="utf-8")
if "def _list_registered_tools" in text:
    print("already applied")
else:
    for old, new in EDITS:
        count = text.count(old)
        if count != 1:
            raise SystemExit(f"{SRV}: expected 1 match, found {count} for {old[:40]!r}")
        text = text.replace(old, new, 1)
    target.write_text(text, encoding="utf-8", newline="")
    subprocess.run(("git", "add", SRV), check=True)
    subprocess.run(("git", "commit", "-m", "feat: add --list-tools to openmed-mcp"), check=True)
    subprocess.run(("git", "push", "origin", f"HEAD:{BRANCH}"), check=True)
    print("pushed", BRANCH)
