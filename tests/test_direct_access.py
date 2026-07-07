"""Tests for the cwltool:DirectAccessRequirement extension.

DirectAccessRequirement lets a process consume a ``File`` input by direct access
to its ``location`` (e.g. streaming a remote object-store/grid URL) instead of
requiring the runner to stage a local copy. When active, a ``File`` whose
``location`` is a non-local IRI is recorded as an unstaged pass-through entry in
the PathMapper rather than being ``os.lstat``-ed and localized.
"""

from pathlib import Path

from cwltool.pathmapper import PathMapper

from .util import get_data, get_main_output

REMOTE = "x-remote://storage.example/dataset/a.root"


def _file(location: str, basename: str) -> dict:
    return {"class": "File", "location": location, "basename": basename}


def test_direct_access_passthrough() -> None:
    """A non-local File location is passed through unstaged."""
    pm = PathMapper(
        [_file(REMOTE, "a.root")],
        basedir="/",
        stagedir="/stage",
        direct_access=True,
    )
    ent = pm.mapper(REMOTE)
    assert ent.resolved == REMOTE  # location preserved as the access handle
    assert ent.target == REMOTE
    assert ent.type == "File"
    assert ent.staged is False


def test_direct_access_falls_back_to_staging_for_local_files(tmp_path: Path) -> None:
    """Local file:// inputs are still staged normally, even under direct access."""
    local = tmp_path / "local.dat"
    local.write_text("hello")
    loc = local.as_uri()
    pm = PathMapper(
        [_file(loc, "local.dat")],
        basedir=str(tmp_path),
        stagedir="/stage",
        direct_access=True,
    )
    ent = pm.mapper(loc)
    assert ent.resolved == str(local)
    assert ent.staged is True


def test_direct_access_end_to_end(tmp_path: Path) -> None:
    """A tool with DirectAccessRequirement runs without staging the remote input."""
    error_code, stdout, stderr = get_main_output(
        [
            "--enable-ext",
            "--outdir",
            str(tmp_path),
            get_data("tests/direct-access.cwl"),
            get_data("tests/direct-access-job.yml"),
        ]
    )
    assert error_code == 0, stderr
    assert (tmp_path / "out.txt").read_text().strip() == REMOTE
