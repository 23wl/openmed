"""One-off edits for files too large to upload through the GitHub tools."""

from __future__ import annotations

import pathlib
import subprocess

MK = "mkdocs.yml"
SRV = "openmed/mcp/server.py"

EDITS = [
    (
        "docs/issue-4866-offset-units",
        "docs: add offset units guide to the docs navigation",
        [
            (
                MK,
                "      - Cross-format Offset Properties: structured/offset-properties.md\n",
                "      - Cross-format Offset Properties: structured/offset-properties.md\n"
                "      - Span Offset Units (Scalar, UTF-8, UTF-16): runtimes/offset-units.md\n",
            ),
        ],
    ),
    (
        "docs/issue-4543-site-readiness-checklist",
        "docs: add site readiness checklist to the docs navigation",
        [
            (
                MK,
                "      - Sealed Holdout Commitments: evaluation/holdout-commitments.md\n",
                "      - Sealed Holdout Commitments: evaluation/holdout-commitments.md\n"
                "      - Site Readiness Checklist: training/site-readiness-checklist.md\n",
            ),
        ],
    ),
    (
        "docs/issue-4984-medspacy-adapter",
        "docs: add medspaCy adapter guide to the docs navigation",
        [
            (
                MK,
                "      - spaCy Pipeline Component: spacy-component.md\n",
                "      - spaCy Pipeline Component: spacy-component.md\n"
                "      - medspaCy ConText Adapter: integrations/medspacy.md\n",
            ),
        ],
    ),
    (
        "docs/issue-4982-presidio-adapter",
        "docs: add Presidio adapter guide to the docs navigation",
        [
            (
                MK,
                "      - Integration Capability Matrix: integrations/matrix.md\n",
                "      - Integration Capability Matrix: integrations/matrix.md\n"
                "      - Microsoft Presidio Adapter: integrations/presidio.md\n",
            ),
        ],
    ),
    (
        "feat/issue-5186-mcp-list-tools",
        "feat: add --list-tools to openmed-mcp",
        [
            (
                SRV,
                r'''        help="Print the OpenMed package version and exit."
    )
    return parser
''',
                r'''        help="Print the OpenMed package version and exit."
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
''',
            ),
            (
                SRV,
                r'''def main(argv: Optional[list[str]] = None) -> int:
''',
                r'''def _list_registered_tools(*, as_json: bool) -> int:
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
                f"{tool['name']}\t{tool['title']}\t{tool['version']}\t"
                f"readOnlyHint={str(hints['readOnlyHint']).lower()} "
                f"destructiveHint={str(hints['destructiveHint']).lower()} "
                f"idempotentHint={str(hints['idempotentHint']).lower()} "
                f"openWorldHint={str(hints['openWorldHint']).lower()}"
            )
    return 0


def main(argv: Optional[list[str]] = None) -> int:
''',
            ),
            (
                SRV,
                r'''        print(openmed.__version__)
        return 0

    transport = args.transport
''',
                r'''        print(openmed.__version__)
        return 0

    if args.list_tools:
        return _list_registered_tools(as_json=args.json)

    transport = args.transport
''',
            ),
        ],
    ),
]


def run(*args: str) -> None:
    subprocess.run(args, check=True)


run("git", "fetch", "origin")

for branch, message, edits in EDITS:
    run("git", "checkout", "-B", branch, f"origin/{branch}")
    for path, old, new in edits:
        target = pathlib.Path(path)
        text = target.read_text(encoding="utf-8")
        count = text.count(old)
        if count != 1:
            raise SystemExit(f"{branch}: {path}: expected 1 match, found {count}")
        target.write_text(text.replace(old, new, 1), encoding="utf-8", newline="")
        run("git", "add", path)
    run("git", "commit", "-m", message)
    run("git", "push", "origin", f"HEAD:{branch}")
    print(f"updated {branch}")
