import base64
import json
import os
import sys
import urllib.request

REPO = "23wl/openmed"
TOKEN = os.environ["GITHUB_TOKEN"]

EDITS = [
    (
        "fix/issue-4867-doctor-unicode",
        "4867",
        "Fixed",
        "- Report the Unicode data version in `openmed doctor` output through a new\n  `unicode_data` check (#4867).",
    ),
    (
        "fix/issue-4546-drift-histogram-bins",
        "4546",
        "Fixed",
        "- Reject score histograms with different bin counts in the drift monitor with\n  `DriftInputError` instead of comparing mismatched bins (#4546).",
    ),
    (
        "fix/issue-5083-maple-manifest-hostile",
        "5083",
        "Fixed",
        "- Reject duplicate keys and non-finite JSON values in the Maple ONNX bundle\n  manifest before reading it (#5083).",
    ),
    (
        "docs/issue-4978-threat-models",
        "4978",
        "Added",
        "- Map disclosure-control metrics to prosecutor, journalist and marketer threat\n  models in the re-identification risk guide (#4978).",
    ),
    (
        "docs/issue-4984-medspacy-adapter",
        "4984",
        "Added",
        "- Add the medspaCy ConText adapter guide and list it in the docs navigation\n  (#4984).",
    ),
    (
        "docs/issue-4543-site-readiness-checklist",
        "4543",
        "Added",
        "- Add a site readiness checklist for offline evaluation at clinical and\n  research sites (#4543).",
    ),
    (
        "docs/issue-4866-offset-units",
        "4866",
        "Added",
        "- Document scalar, UTF-8 and UTF-16 span offset units in a new runtime guide\n  and link it from the decoding offset contract (#4866).",
    ),
    (
        "docs/issue-4982-presidio-adapter",
        "4982",
        "Added",
        "- Add the Microsoft Presidio adapter guide, list it in the docs navigation and\n  point the Presidio capability at the new guide (#4982).",
    ),
    (
        "feat/issue-5186-mcp-list-tools",
        "5186",
        "Added",
        "- Add `--list-tools` and `--json` options to `openmed-mcp` to print the\n  registered MCP tools and exit without starting a server (#5186).",
    ),
]


def api(method, path, data=None):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(data).encode("utf-8") if data is not None else None,
        method=method,
        headers={
            "Authorization": "Bearer " + TOKEN,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def main():
    failures = 0
    for branch, issue, section, entry in EDITS:
        try:
            info = api(
                "GET",
                f"/repos/{REPO}/contents/CHANGELOG.md?ref={branch}",
            )
            text = base64.b64decode(info["content"]).decode("utf-8")
            old = "## [Unreleased]\n\n## [4.3.0]"
            if text.count(old) != 1:
                raise RuntimeError("unexpected Unreleased section at top")
            if f"(#{issue})" in text[: text.index("## [4.3.0]")]:
                print(f"{branch}: entry for #{issue} exists, skipped")
                continue
            new = (
                "## [Unreleased]\n\n### "
                + section
                + "\n\n"
                + entry
                + "\n\n## [4.3.0]"
            )
            new_text = text.replace(old, new, 1)
            payload = {
                "message": f"chore: add changelog entry for #{issue}",
                "content": base64.b64encode(new_text.encode("utf-8")).decode("ascii"),
                "sha": info["sha"],
                "branch": branch,
                "committer": {
                    "name": "23wl",
                    "email": "23wl@users.noreply.github.com",
                },
                "author": {"name": "23wl", "email": "23wl@users.noreply.github.com"},
            }
            res = api("PUT", f"/repos/{REPO}/contents/CHANGELOG.md", payload)
            print(f"{branch}: committed {res['commit']['sha']}")
        except Exception as exc:
            failures += 1
            print(f"{branch}: ERROR {exc}", file=sys.stderr)
    return 1 if failures else 0


sys.exit(main())
