import json
import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[3] / "primitive/release/draft/regroup/update.sh"

#: `gh api` against one draft kept in a file. As GitHub does, an update without a tag loses the draft's tag.
GH = """#!/usr/bin/env python3
import json, os, sys
from pathlib import Path

args = sys.argv[1:]
store = Path(os.environ["DRAFT"])
draft = json.loads(store.read_text())
assert args[0] == "api" and "repos/owner/project/releases/42" in args, args
if "PATCH" not in args:
    assert args[args.index("--jq") + 1] == ".tag_name", args
    print(draft["tag_name"])
    sys.exit()
fields = dict(args[i + 1].split("=", 1) for i, arg in enumerate(args) if arg in ("-f", "-F"))
draft["tag_name"] = fields.get("tag_name", "untagged-0c8683abdfce702c000e")
draft["body"] = Path(fields["body"].removeprefix("@")).read_text()
store.write_text(json.dumps(draft))
"""


@pytest.mark.parametrize("tag", ["3.1.0", "v0.5.0", "3.0.0-dev.17+a92e014"])
def test_a_draft_keeps_its_tag_when_its_body_is_replaced(tmp_path: Path, tag: str):
    gh = tmp_path / "bin/gh"
    gh.parent.mkdir()
    gh.write_text(GH)
    gh.chmod(0o755)
    draft = tmp_path / "draft.json"
    draft.write_text(json.dumps({"tag_name": tag, "body": "old"}))
    body = tmp_path / "body.md"
    body.write_text("# Changelog\n\n* A = B\n")

    subprocess.run(
        ["bash", str(SCRIPT), "42", str(body)],
        env={
            **os.environ,
            "PATH": f"{gh.parent}{os.pathsep}{os.environ['PATH']}",
            "GITHUB_REPOSITORY": "owner/project",
            "DRAFT": str(draft),
        },
        check=True,
    )

    assert json.loads(draft.read_text()) == {"tag_name": tag, "body": "# Changelog\n\n* A = B\n"}
