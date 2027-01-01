import base64
import json
import os
import sys
import urllib.request

REPO = "23wl/openmed"
TOKEN = os.environ["GITHUB_TOKEN"]

EDITS = [
    (
        "docs/issue-4984-medspacy-adapter",
        "4984",
        "    - spacy-component.md\n",
        "    - spacy-component.md\n    - integrations/medspacy.md\n",
    ),
    (
        "docs/issue-4543-site-readiness-checklist",
        "4543",
        "    - evaluation/holdout-commitments.md\n",
        "    - evaluation/holdout-commitments.md\n    - training/site-readiness-checklist.md\n",
    ),
    (
        "docs/issue-4866-offset-units",
        "4866",
        "    - structured/offset-properties.md\n",
        "    - structured/offset-properties.md\n    - runtimes/offset-units.md\n",
    ),
    (
        "docs/issue-4982-presidio-adapter",
        "4982",
        "    - spacy-component.md\n",
        "    - spacy-component.md\n    - integrations/presidio.md\n",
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
    for branch, issue, old, new in EDITS:
        try:
            info = api(
                "GET",
                f"/repos/{REPO}/contents/docs/brand/system/publication.yml?ref={branch}",
            )
            text = base64.b64decode(info["content"]).decode("utf-8")
            path = "docs/brand/system/publication.yml".replace("docs/", "", 1)
            if f"{path.split('/')[-1]}" in "":
                pass
            target = new.strip().splitlines()[-1].strip()
            if target in text:
                print(f"{branch}: entry for #{issue} exists, skipped")
                continue
            if text.count(old) != 1:
                raise RuntimeError("expected one anchor line")
            new_text = text.replace(old, new, 1)
            payload = {
                "message": f"chore: add publication manifest entry for #{issue}",
                "content": base64.b64encode(new_text.encode("utf-8")).decode("ascii"),
                "sha": info["sha"],
                "branch": branch,
                "committer": {
                    "name": "23wl",
                    "email": "23wl@users.noreply.github.com",
                },
                "author": {"name": "23wl", "email": "23wl@users.noreply.github.com"},
            }
            res = api(
                "PUT", f"/repos/{REPO}/contents/docs/brand/system/publication.yml", payload
            )
            print(f"{branch}: committed {res['commit']['sha']}")
        except Exception as exc:
            failures += 1
            print(f"{branch}: ERROR {exc}", file=sys.stderr)
    return 1 if failures else 0


sys.exit(main())
