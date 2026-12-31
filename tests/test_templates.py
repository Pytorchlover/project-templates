"""End-to-end rendering and validation tests for all 4 Copier templates."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import copier
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def _run(cmd: list[str], cwd: Path) -> None:
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    proc = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True)
    assert proc.returncode == 0, (
        f"Command failed ({proc.returncode}): {' '.join(cmd)}\n"
        f"--- stdout ---\n{proc.stdout}\n"
        f"--- stderr ---\n{proc.stderr}"
    )


def test_python_cli_lib_template(tmp_path: Path) -> None:
    dst = tmp_path / "demo-cli"
    copier.run_copy(
        str(REPO_ROOT),
        str(dst),
        data={
            "project_type": "python-cli-lib",
            "project_name": "Demo CLI",
            "project_slug": "demo-cli",
            "package_name": "demo_cli",
        },
        defaults=True,
        vcs_ref="HEAD",
    )
    assert (dst / ".copier-answers.yml").is_file()
    assert (dst / "AGENTS.md").is_file()
    assert (dst / "docs" / "rules" / "project-context.md").is_file()
    assert (dst / "src" / "demo_cli" / "cli.py").is_file()
    _run(["uv", "sync", "--group", "dev"], cwd=dst)
    _run(["make", "check"], cwd=dst)


def test_ml_research_template(tmp_path: Path) -> None:
    dst = tmp_path / "demo-ml"
    copier.run_copy(
        str(REPO_ROOT),
        str(dst),
        data={
            "project_type": "ml-research",
            "project_name": "Demo ML",
            "project_slug": "demo-ml",
            "package_name": "demo_ml",
        },
        defaults=True,
        vcs_ref="HEAD",
    )
    assert (dst / "configs" / "baseline.yaml").is_file()
    assert (dst / "scripts" / "train.py").is_file()
    _run(["uv", "sync", "--group", "dev"], cwd=dst)
    _run(["make", "check"], cwd=dst)
    _run(["make", "train"], cwd=dst)


@pytest.mark.parametrize("include_worker", [True, False])
def test_python_service_template(tmp_path: Path, include_worker: bool) -> None:
    suffix = "worker" if include_worker else "api"
    dst = tmp_path / f"demo-svc-{suffix}"
    copier.run_copy(
        str(REPO_ROOT),
        str(dst),
        data={
            "project_type": "python-service",
            "project_name": "Demo Service",
            "project_slug": f"demo-svc-{suffix}",
            "package_name": "demo_svc",
            "include_worker": include_worker,
        },
        defaults=True,
        vcs_ref="HEAD",
    )
    assert (dst / "src" / "demo_svc" / "worker.py").exists() is include_worker
    assert (dst / "src" / "demo_svc" / "worker_runtime").exists() is include_worker
    _run(["uv", "sync", "--group", "dev"], cwd=dst)
    _run(["make", "check"], cwd=dst)


def test_fullstack_fastapi_vue_template(tmp_path: Path) -> None:
    dst = tmp_path / "demo-fullstack"
    copier.run_copy(
        str(REPO_ROOT),
        str(dst),
        data={
            "project_type": "fullstack-fastapi-vue",
            "project_name": "Demo Fullstack",
            "project_slug": "demo-fullstack",
            "package_name": "demo_fullstack",
            "include_worker": True,
        },
        defaults=True,
        vcs_ref="HEAD",
    )
    assert (dst / "DESIGN.md").is_file()
    assert (dst / "docs" / "rules" / "project-context.md").is_file()
    assert (dst / "backend" / "src" / "demo_fullstack" / "api.py").is_file()
    assert (dst / "web" / "src" / "views" / "HomeView.vue").is_file()
    _run(["make", "sync"], cwd=dst)
    _run(["make", "check"], cwd=dst)
