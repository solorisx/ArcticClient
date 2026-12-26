import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

import generate_sync
from arcticlink import Scope
from arcticlink._operations import ALL_OPERATIONS

ROOT = Path(__file__).parent.parent
COVERAGE = ROOT / "docs" / "coverage.md"


def workflow_jobs(name: str) -> dict[str, Any]:
    if not (ROOT / ".github").exists():
        pytest.skip("the source archive contains no workflows")
    text = (ROOT / ".github" / "workflows" / f"{name}.yml").read_text(encoding="utf-8")
    return yaml.safe_load(text)["jobs"]


def step_index(job: dict[str, Any], text: str) -> int:
    (index,) = [
        index
        for index, step in enumerate(job["steps"])
        if text in step.get("run", "") or text in step.get("uses", "")
    ]
    return index


def test_coverage_matrix_is_complete() -> None:
    lines = COVERAGE.read_text(encoding="utf-8").splitlines()
    rows = [line for line in lines if line.startswith("| `GET ")]
    assert len(rows) == len(ALL_OPERATIONS) == 25
    for operation in ALL_OPERATIONS:
        (row,) = [line for line in rows if f"`GET {operation.path}`" in line]
        if operation.scope:
            assert f"`{operation.scope}`" in row


def test_every_scope_is_used() -> None:
    assert {operation.scope for operation in ALL_OPERATIONS} - {None} == set(Scope)


def test_sync_code_is_up_to_date(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["generate_sync.py", "--check"])
    assert generate_sync.main() == 0


def test_release_publishes_the_tested_distributions() -> None:
    ci, release = workflow_jobs("ci"), workflow_jobs("release")
    build, publish = ci["build"], release["publish"]

    # The files are built once, and uploaded only after all checks have passed on them.
    builds = [
        step
        for job in (*ci.values(), *release.values())
        for step in job.get("steps", [])
        if "uv build" in step.get("run", "")
    ]
    assert len(builds) == 1
    order = ["setup-uv", "uv build", "twine check", "smoke_test.py", "upload-artifact"]
    positions = [step_index(build, text) for text in order]
    assert positions == sorted(positions)
    assert build["steps"][positions[0]]["with"]["enable-cache"] is False

    uploaded = build["steps"][positions[-1]]["with"]
    downloaded = publish["steps"][step_index(publish, "download-artifact")]["with"]
    assert uploaded["name"] == downloaded["name"]
    assert uploaded["if-no-files-found"] == "error"


def test_release_is_gated() -> None:
    release = workflow_jobs("release")
    publish = release["publish"]
    assert release["ci"]["uses"] == "./.github/workflows/ci.yml"
    assert release["ci"]["needs"] == "tag"
    assert "GITHUB_REF_NAME" in release["tag"]["steps"][-1]["run"]
    assert publish["needs"] == "ci"
    assert publish["environment"] == "pypi"
    assert publish["permissions"] == {"id-token": "write"}
    assert all("permissions" not in job for name, job in release.items() if name != "publish")
    assert not any("if" in job or "continue-on-error" in job for job in release.values())


def is_ignored(path: str) -> bool:
    git = shutil.which("git")
    if git is None or not (ROOT / ".git").exists():
        pytest.skip("needs a git checkout")
    # Without --no-index, tracked files would never be reported.
    command = [git, "check-ignore", "--quiet", "--no-index", path]
    status = subprocess.run(command, cwd=ROOT, check=False).returncode  # noqa: S603
    assert status in {0, 1}
    return status == 0


@pytest.mark.parametrize(
    "path",
    [
        ".env",
        ".env.local",
        "token.json",
        "tokens.json",
        "user.token.json",
        "scripts/token.json",
        "swagger.yaml",
        "swagger.yml",
        "swagger.json",
    ],
)
def test_private_files_are_ignored(path: str) -> None:
    assert is_ignored(path)


def test_public_files_are_not_ignored() -> None:
    fixtures = [path.relative_to(ROOT).as_posix() for path in ROOT.glob("tests/fixtures/*")]
    assert fixtures
    for path in (".env.example", "uv.lock", *fixtures):
        assert not is_ignored(path), path
