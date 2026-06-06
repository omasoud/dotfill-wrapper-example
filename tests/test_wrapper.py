"""Tests for dotfill-wrapper-example config sync and entrypoint delegation."""

from __future__ import annotations

import tomllib
from importlib.resources import files
from pathlib import Path
from unittest.mock import patch

import pytest

from dotfill.config_loader import build_effective_config
from dotfill.config_paths import ConfigContext
from dotfill_wrapper_example import (
    PROFILE_NAME,
    _before_config_load,
    _seed_user_config_for_context,
    _sync_common_for_context,
    main,
)


@pytest.fixture
def bundled_bytes() -> bytes:
    """Return the bundled managed baseline config."""
    return files("dotfill_wrapper_example").joinpath("config_common.toml").read_bytes()


@pytest.fixture
def template_bytes() -> bytes:
    """Return the bundled user config starter template."""
    return (
        files("dotfill_wrapper_example")
        .joinpath("config_user_template.toml")
        .read_bytes()
    )


@pytest.fixture
def profile_dir(tmp_path: Path) -> Path:
    """Return a temporary example profile directory."""
    path = tmp_path / "profiles" / PROFILE_NAME
    path.mkdir(parents=True)
    return path


@pytest.fixture
def ctx(profile_dir: Path) -> ConfigContext:
    """Return a ConfigContext pointing at the temporary profile directory."""
    return ConfigContext(
        config_root=profile_dir.parent.parent,
        profile=PROFILE_NAME,
        config_dir=profile_dir,
        common_config_path=profile_dir / "config_common.toml",
        user_config_path=profile_dir / "config.toml",
    )


def test_bundled_common_config_is_readable_and_valid(bundled_bytes: bytes) -> None:
    assert bundled_bytes.startswith(b"# Managed by dotfill-wrapper-example")

    parsed = tomllib.loads(bundled_bytes.decode("utf-8"))
    assert parsed["version"] == 1
    assert parsed["name"] == PROFILE_NAME

    config = build_effective_config(parsed)
    assert "WORK_EMAIL" in config.identities
    assert "WORK_USER" in config.identities
    assert "EXAMPLE_API" in config.services
    assert config.services["EXAMPLE_API"].token_var == "EXAMPLE_API_TOKEN"


def test_bundled_user_template_is_readable_and_overlay_only(
    template_bytes: bytes,
) -> None:
    parsed = tomllib.loads(template_bytes.decode("utf-8"))
    assert parsed == {"version": 1}


def test_sync_creates_common_config_when_missing(
    ctx: ConfigContext, bundled_bytes: bytes
) -> None:
    assert not ctx.common_config_path.exists()

    _sync_common_for_context(ctx)

    assert ctx.common_config_path.read_bytes() == bundled_bytes


def test_sync_creates_parent_directory_when_missing(
    tmp_path: Path, bundled_bytes: bytes
) -> None:
    profile_dir = tmp_path / "new-root" / "profiles" / PROFILE_NAME
    ctx = ConfigContext(
        config_root=tmp_path / "new-root",
        profile=PROFILE_NAME,
        config_dir=profile_dir,
        common_config_path=profile_dir / "config_common.toml",
        user_config_path=profile_dir / "config.toml",
    )

    _sync_common_for_context(ctx)

    assert ctx.common_config_path.read_bytes() == bundled_bytes


def test_sync_is_idempotent_when_content_matches(ctx: ConfigContext) -> None:
    _sync_common_for_context(ctx)
    first_mtime = ctx.common_config_path.stat().st_mtime_ns

    _sync_common_for_context(ctx)
    second_mtime = ctx.common_config_path.stat().st_mtime_ns

    assert first_mtime == second_mtime


def test_sync_replaces_diverged_common_config(
    ctx: ConfigContext, bundled_bytes: bytes
) -> None:
    ctx.common_config_path.write_text("# user edited this\nversion = 99\n")

    _sync_common_for_context(ctx)

    assert ctx.common_config_path.read_bytes() == bundled_bytes


def test_sync_never_creates_user_config(ctx: ConfigContext) -> None:
    _sync_common_for_context(ctx)

    assert not ctx.user_config_path.exists()


def test_sync_never_modifies_user_config(ctx: ConfigContext) -> None:
    user_content = b"version = 1\n[services.EXAMPLE_API]\nenabled = false\n"
    ctx.user_config_path.write_bytes(user_content)

    _sync_common_for_context(ctx)

    assert ctx.user_config_path.read_bytes() == user_content


def test_sync_never_deletes_user_config(ctx: ConfigContext) -> None:
    ctx.user_config_path.write_text("# my config", encoding="utf-8")

    _sync_common_for_context(ctx)

    assert ctx.user_config_path.exists()


def test_seed_user_config_creates_when_missing(
    ctx: ConfigContext, template_bytes: bytes
) -> None:
    assert not ctx.user_config_path.exists()

    _seed_user_config_for_context(ctx)

    assert ctx.user_config_path.read_bytes() == template_bytes


def test_seed_user_config_creates_parent_directory_when_missing(
    tmp_path: Path, template_bytes: bytes
) -> None:
    profile_dir = tmp_path / "new-root" / "profiles" / PROFILE_NAME
    ctx = ConfigContext(
        config_root=tmp_path / "new-root",
        profile=PROFILE_NAME,
        config_dir=profile_dir,
        common_config_path=profile_dir / "config_common.toml",
        user_config_path=profile_dir / "config.toml",
    )

    _seed_user_config_for_context(ctx)

    assert ctx.user_config_path.read_bytes() == template_bytes


def test_seed_user_config_does_not_overwrite_existing(ctx: ConfigContext) -> None:
    existing = b"version = 1\n[services.EXAMPLE_API]\nenabled = false\n"
    ctx.user_config_path.write_bytes(existing)

    _seed_user_config_for_context(ctx)

    assert ctx.user_config_path.read_bytes() == existing


def test_seed_user_config_does_not_overwrite_empty_existing(
    ctx: ConfigContext,
) -> None:
    ctx.user_config_path.write_bytes(b"")

    _seed_user_config_for_context(ctx)

    assert ctx.user_config_path.read_bytes() == b""


def test_before_config_load_syncs_common_and_seeds_user_config(
    ctx: ConfigContext,
    bundled_bytes: bytes,
    template_bytes: bytes,
) -> None:
    _before_config_load(ctx)

    assert ctx.common_config_path.read_bytes() == bundled_bytes
    assert ctx.user_config_path.read_bytes() == template_bytes


def test_main_calls_run_dotfill_with_locked_profile() -> None:
    with patch("dotfill_wrapper_example.run_dotfill", return_value=0) as mock_run:
        result = main()

    assert result == 0
    mock_run.assert_called_once()
    call_kwargs = mock_run.call_args.kwargs
    assert call_kwargs["locked_profile"] == PROFILE_NAME
    assert call_kwargs["program_name"] == "example-dotfill"
    assert call_kwargs["before_config_load"] is _before_config_load


def test_main_returns_exit_code_from_run_dotfill() -> None:
    with patch("dotfill_wrapper_example.run_dotfill", return_value=42):
        assert main() == 42
