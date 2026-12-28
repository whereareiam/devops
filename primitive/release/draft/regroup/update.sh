#!/usr/bin/env bash
# Replaces the body of a draft release: update.sh <release id> <body file>
set -euo pipefail

release="repos/$GITHUB_REPOSITORY/releases/$1"

# GitHub replaces a draft's tag with untagged-<hash> when an update leaves it out.
tag="$(gh api "$release" --jq .tag_name)"
gh api --method PATCH "$release" --silent -f tag_name="$tag" -F body=@"$2"
