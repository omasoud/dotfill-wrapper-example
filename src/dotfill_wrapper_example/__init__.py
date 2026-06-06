"""Example profile wrapper for dotfill."""

from __future__ import annotations

import logging
import os
from importlib.metadata import PackageNotFoundError, version
from importlib.resources import files
from pathlib import Path

from dotfill.config_paths import ConfigContext
from dotfill.entrypoints import run_dotfill

PROFILE_NAME = "example"

_log = logging.getLogger(__name__)

try:
    __version__ = version("dotfill-wrapper-example")
except PackageNotFoundError:
    __version__ = "0.0.0"


def _sync_common_for_context(ctx: ConfigContext) -> None:
    """Sync the bundled baseline config into the resolved profile directory."""
    common: Path = ctx.common_config_path
    bundled = (
        files("dotfill_wrapper_example").joinpath("config_common.toml").read_bytes()
    )

    if common.exists() and common.read_bytes() == bundled:
        _log.debug("config_common.toml is up to date")
        return

    common.parent.mkdir(parents=True, exist_ok=True)
    tmp = common.with_name(f"config_common.{os.getpid()}.tmp")
    tmp.write_bytes(bundled)
    tmp.replace(common)
    _log.info("Synced config_common.toml to %s", common)


def _seed_user_config_for_context(ctx: ConfigContext) -> None:
    """Seed a starter config.toml exactly once."""
    user: Path = ctx.user_config_path
    if user.exists():
        return

    template = (
        files("dotfill_wrapper_example")
        .joinpath("config_user_template.toml")
        .read_bytes()
    )
    user.parent.mkdir(parents=True, exist_ok=True)
    tmp = user.with_name(f"config.{os.getpid()}.tmp")
    tmp.write_bytes(template)
    tmp.replace(user)
    _log.info("Seeded starter config.toml at %s", user)


def _before_config_load(ctx: ConfigContext) -> None:
    """Prepare the example profile directory before dotfill loads TOML."""
    _sync_common_for_context(ctx)
    _seed_user_config_for_context(ctx)


def main() -> int:
    """Example profile wrapper entrypoint for dotfill."""
    return run_dotfill(
        locked_profile=PROFILE_NAME,
        program_name="example-dotfill",
        before_config_load=_before_config_load,
    )
