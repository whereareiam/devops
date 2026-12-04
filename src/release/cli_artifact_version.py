from __future__ import annotations

import argparse

from release.version import artifact_version


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the version a build's artifacts are published under.")
    parser.add_argument("--requested", default="", help="Version asked for, such as a release's tag; empty for a development build")
    parser.add_argument("--next-release", default="", help="The next release, such as 3.0.0, for a development build")
    parser.add_argument("--commits", default=0, type=int, help="Commits since the last release, for a development build")
    parser.add_argument("--commit", default="", help="The commit built, for a development build")
    args = parser.parse_args()

    print(artifact_version(args.requested, args.next_release, args.commits, args.commit))
