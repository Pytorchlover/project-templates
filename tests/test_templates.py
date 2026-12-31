"""End-to-end rendering, smoke, negative-gate, and update tests for all 4 templates."""

from __future__ import annotations

import os
import subprocess
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import copier
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def _clean_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        cmd, cwd=cwd, env=_clean_env(), text=True, capture_output=True
    )
    assert proc.returncode == 0, (
        f"Command failed ({proc.returncode}): {' '.join(cmd)}\n"
        f"--- stdout ---\n{proc.stdout}\n"
        f"--- stderr ---\n{proc.stderr}"
    )
    return proc


def _run_expect_fail(
    cmd: list[str],
    cwd: Path,
    expected_snippet: str = "",
) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        cmd, cwd=cwd, env=_clean_env(), text=True, capture_output=True
    )
    combined = f"{proc.stdout}\n{proc.stderr}"
    assert proc.returncode != 0, (
        f"Expected command to fail, but it passed: {' '.join(cmd)}\n"
        f"--- output ---\n{combined}"
    )
    if expected_snippet:
        assert expected_snippet in combined, (
            f"Expected {expected_snippet!r} in failure output:\n{combined}"
        )
    return proc


@contextmanager
def _temporary_edit(path: Path, new_content: str) -> Iterator[None]:
    original = path.read_text(encoding="utf-8") if path.exists() else None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(new_content, encoding="utf-8")
    try:
        yield
    finally:
        if original is None:
            path.unlink(missing_ok=True)
        else:
            path.write_text(original, encoding="utf-8")


def _git_init_and_commit(repo: Path, message: str = "init") -> None:
    _run(["git", "init", "-q"], cwd=repo)
    _run(["git", "config", "user.name", "Template Test"], cwd=repo)
    _run(["git", "config", "user.email", "test@example.com"], cwd=repo)
    _run(["git", "add", "-A"], cwd=repo)
    _run(["git", "commit", "-q", "-m", message], cwd=repo)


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

    # Negative gate: relative import from core/ to cli.py must be caught by AST check.
    core_file = dst / "src" / "demo_cli" / "core" / "greeting.py"
    with _temporary_edit(
        core_file,
        "from .. import cli\n\n" + core_file.read_text(encoding="utf-8"),
    ):
        _run_expect_fail(
            [
                "uv",
                "run",
                "pytest",
                "-q",
                "tests/test_architecture_contracts.py",
                "-k",
                "test_core_does_not_import_cli_layer",
            ],
            cwd=dst,
            expected_snippet="demo_cli.cli",
        )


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
    _git_init_and_commit(dst)
    assert (dst / "configs" / "baseline.yaml").is_file()
    assert (dst / "scripts" / "train.py").is_file()
    _run(["uv", "sync", "--group", "dev"], cwd=dst)
    _run(["make", "check"], cwd=dst)
    _run(["make", "train"], cwd=dst)

    # Negative gate 1: relative import from models/ to train/ must fail.
    model_file = dst / "src" / "demo_ml" / "models" / "baseline.py"
    with _temporary_edit(
        model_file,
        "from ..train import trainer\n\n" + model_file.read_text(encoding="utf-8"),
    ):
        _run_expect_fail(
            [
                "uv",
                "run",
                "pytest",
                "-q",
                "tests/test_architecture_contracts.py",
                "-k",
                "test_models_stay_decoupled_from_train_and_infer",
            ],
            cwd=dst,
            expected_snippet="demo_ml.train",
        )

    # Negative gate 2: forbidden artifact suffix under src/<pkg>/data/ must fail.
    leaked_artifact = dst / "src" / "demo_ml" / "data" / "leak.parquet"
    with _temporary_edit(leaked_artifact, "not-a-real-parquet"):
        _run_expect_fail(
            [
                "uv",
                "run",
                "pytest",
                "-q",
                "tests/test_architecture_contracts.py",
                "-k",
                "test_no_model_weights_or_large_files_in_source_tree",
            ],
            cwd=dst,
            expected_snippet="leak.parquet",
        )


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
    _run(["make", "smoke"], cwd=dst)

    if not include_worker:
        return

    # Negative gate 1: relative import from domain service to api.py must fail.
    service_file = dst / "src" / "demo_svc" / "domains" / "items" / "service.py"
    with _temporary_edit(
        service_file,
        "from . import api\n\n" + service_file.read_text(encoding="utf-8"),
    ):
        _run_expect_fail(
            [
                "uv",
                "run",
                "pytest",
                "-q",
                "tests/test_architecture_contracts.py",
                "-k",
                "test_domain_logic_never_imports_http_routers",
            ],
            cwd=dst,
            expected_snippet="demo_svc.domains.items.api",
        )

    # Negative gate 2: /api/* route missing response_model must fail.
    api_file = dst / "src" / "demo_svc" / "domains" / "items" / "api.py"
    missing_model_route = (
        '\n\n@router.get("/untyped")\ndef untyped_route() -> dict[str, str]:\n'
        '    return {"ok": "no"}\n'
    )
    with _temporary_edit(
        api_file,
        api_file.read_text(encoding="utf-8") + missing_model_route,
    ):
        _run_expect_fail(
            [
                "uv",
                "run",
                "pytest",
                "-q",
                "tests/test_architecture_contracts.py",
                "-k",
                "test_all_api_routes_declare_response_model",
            ],
            cwd=dst,
            expected_snippet="/api/v1/items/untyped",
        )

    # Negative gate 3: function > 80 lines must fail size contract.
    long_fn = "\n\ndef too_long() -> int:\n" + "    x = 1\n" * 85 + "    return x\n"
    with _temporary_edit(
        service_file,
        service_file.read_text(encoding="utf-8") + long_fn,
    ):
        _run_expect_fail(
            [
                "uv",
                "run",
                "pytest",
                "-q",
                "tests/test_architecture_contracts.py",
                "-k",
                "test_file_and_function_size_limits",
            ],
            cwd=dst,
            expected_snippet="too_long",
        )

    # Negative gate 4: broken relative markdown link must fail doc-link check.
    docs_readme = dst / "docs" / "README.md"
    with _temporary_edit(
        docs_readme,
        docs_readme.read_text(encoding="utf-8") + "\n- [Missing](rules/nope.md)\n",
    ):
        _run_expect_fail(
            [
                "uv",
                "run",
                "pytest",
                "-q",
                "tests/test_architecture_contracts.py",
                "-k",
                "test_no_broken_relative_doc_links",
            ],
            cwd=dst,
            expected_snippet="rules/nope.md",
        )


@pytest.mark.parametrize("include_worker", [True, False])
def test_fullstack_fastapi_vue_template(tmp_path: Path, include_worker: bool) -> None:
    suffix = "worker" if include_worker else "api"
    dst = tmp_path / f"demo-fullstack-{suffix}"
    copier.run_copy(
        str(REPO_ROOT),
        str(dst),
        data={
            "project_type": "fullstack-fastapi-vue",
            "project_name": "Demo Fullstack",
            "project_slug": f"demo-fullstack-{suffix}",
            "package_name": "demo_fullstack",
            "include_worker": include_worker,
        },
        defaults=True,
        vcs_ref="HEAD",
    )
    assert (dst / "DESIGN.md").is_file()
    assert (dst / "docs" / "rules" / "project-context.md").is_file()
    assert (dst / "backend" / "src" / "demo_fullstack" / "api.py").is_file()
    assert (
        dst / "backend" / "src" / "demo_fullstack" / "worker.py"
    ).exists() is include_worker
    assert (dst / "web" / "src" / "views" / "HomeView.vue").is_file()
    _run(["make", "sync"], cwd=dst)
    _run(["make", "check"], cwd=dst)
    _run(["make", "smoke"], cwd=dst)

    if not include_worker:
        return

    # Negative gate 1: OpenAPI drift must fail check-openapi.
    openapi_ts = dst / "web" / "src" / "generated" / "openapi.ts"
    with _temporary_edit(
        openapi_ts,
        openapi_ts.read_text(encoding="utf-8") + "\n// deliberate drift\n",
    ):
        _run_expect_fail(["make", "check-openapi"], cwd=dst)

    # Negative gate 2: raw hex / <12px font / unguarded @keyframes in .scss must fail.
    bad_scss = dst / "web" / "src" / "styles" / "bad.scss"
    with _temporary_edit(
        bad_scss,
        ".bad { color: #ff0000; font-size: 10px; }\n"
        "@keyframes spin { to { opacity: 0; } }\n",
    ):
        _run_expect_fail(["pnpm", "run", "test"], cwd=dst / "web")


@pytest.mark.parametrize(
    ("project_type", "package_name", "extra_data"),
    [
        ("python-cli-lib", "upd_cli", {}),
        ("ml-research", "upd_ml", {}),
        ("python-service", "upd_svc", {"include_worker": True}),
        ("fullstack-fastapi-vue", "upd_full", {"include_worker": False}),
    ],
)
def test_copier_update_preserves_user_edits(
    tmp_path: Path,
    project_type: str,
    package_name: str,
    extra_data: dict[str, object],
) -> None:
    dst = tmp_path / f"update-{project_type}"
    copier.run_copy(
        str(REPO_ROOT),
        str(dst),
        data={
            "project_type": project_type,
            "project_name": "Update Demo",
            "project_slug": f"update-{project_type}",
            "package_name": package_name,
            **extra_data,
        },
        defaults=True,
        vcs_ref="v0.2.0",
    )
    _git_init_and_commit(dst, "initial render from v0.2.0")

    # Simulate real user work: custom ADR + filled project context.
    custom_adr = dst / "docs" / "decisions" / "0002-custom-choice.md"
    custom_adr.write_text(
        "# 0002 Custom Choice\n\nKeep user decisions.\n", encoding="utf-8"
    )
    context_doc = dst / "docs" / "rules" / "project-context.md"
    context_doc.write_text(
        context_doc.read_text(encoding="utf-8") + "\n- Custom redline: preserved\n",
        encoding="utf-8",
    )
    _run(["git", "add", "-A"], cwd=dst)
    _run(["git", "commit", "-q", "-m", "user edits"], cwd=dst)

    copier.run_update(
        str(dst),
        defaults=True,
        overwrite=True,
        vcs_ref="HEAD",
    )
    assert custom_adr.is_file()
    assert "Custom redline: preserved" in context_doc.read_text(encoding="utf-8")
    assert (dst / ".copier-answers.yml").is_file()
    if project_type == "fullstack-fastapi-vue":
        assert not (dst / "backend" / "src" / package_name / "worker.py").exists()
