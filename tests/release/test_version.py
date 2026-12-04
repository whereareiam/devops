import pytest

from release.version import artifact_version, normalize_version


def test_a_development_build_is_the_next_release_with_its_count_and_commit():
    assert artifact_version("", "3.0.0", 17, "e447624c947d9ad36b30cf4650b11725534b4619") == "3.0.0-dev.17+e447624"


def test_the_next_release_may_be_a_tag():
    assert artifact_version("", "v0.4.1", 2, "e447624") == "0.4.1-dev.2+e447624"


def test_a_build_on_the_release_itself_counts_zero():
    assert artifact_version("", "3.0.0", 0, "e447624") == "3.0.0-dev.0+e447624"


def test_a_requested_version_is_used_without_its_v():
    assert artifact_version("v3.0.0", "3.1.0", 4, "e447624") == "3.0.0"


@pytest.mark.parametrize("next_release", ["", "3.0", "3.0.0-rc.1", "dev"])
def test_a_development_build_needs_a_release_version(next_release):
    with pytest.raises(ValueError, match="next release"):
        artifact_version("", next_release, 1, "e447624")


def test_a_development_build_needs_a_count_that_is_not_negative():
    with pytest.raises(ValueError, match="commits since the last release"):
        artifact_version("", "3.0.0", -1, "e447624")


@pytest.mark.parametrize("commit", ["", "e44762", "main", "E447624"])
def test_a_development_build_needs_a_commit_hash(commit):
    with pytest.raises(ValueError, match="commit must be"):
        artifact_version("", "3.0.0", 1, commit)


def test_a_requested_version_must_be_an_artifact_version():
    with pytest.raises(ValueError, match="Invalid artifact version"):
        artifact_version("3.0.0 beta", "", 0, "")


def test_normalize_version_drops_space_and_the_tag_v():
    assert normalize_version(" v1.2.3 ") == "1.2.3"
