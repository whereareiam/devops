from __future__ import annotations

import re


RELEASE_PATTERN = re.compile(r"\d+\.\d+\.\d+")
ARTIFACT_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]*")
COMMIT_PATTERN = re.compile(r"[0-9a-f]{7,40}")


def artifact_version(requested: str, next_release: str, commits: int, commit: str) -> str:
    """Returns the version a build's artifacts are published under.

    A requested version, such as a release's tag ``v3.0.0``, is used as it is, without its ``v``. Without
    one the build is a development build of the next release, ``3.0.0-dev.17+a92e014``: ``17`` counts the
    commits since the last release, so later builds order after earlier ones, and ``a92e014`` is the
    commit, as build metadata that takes no part in the order. Gradle orders it above every earlier
    release, such as ``2.1.0``, and below ``3.0.0`` itself, so a development build wins over an older
    release that another library depends on.
    """
    requested = normalize_version(requested)
    if requested:
        if not ARTIFACT_PATTERN.fullmatch(requested):
            raise ValueError(f"Invalid artifact version: {requested}")

        return requested

    next_release = normalize_version(next_release)
    if not RELEASE_PATTERN.fullmatch(next_release):
        raise ValueError(f"The next release must be a version such as 3.0.0, not {next_release!r}")
    if commits < 0:
        raise ValueError(f"The commits since the last release can't be {commits}")
    if not COMMIT_PATTERN.fullmatch(commit):
        raise ValueError(f"The commit must be a hexadecimal hash, not {commit!r}")

    return f"{next_release}-dev.{commits}+{commit[:7]}"


def normalize_version(version: str) -> str:
    """Returns a version without surrounding space and without the ``v`` of a tag such as ``v3.0.0``."""
    version = version.strip()

    return version[1:] if version.startswith("v") else version
