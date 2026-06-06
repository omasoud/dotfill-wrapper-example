# dotfill-wrapper-example implementation plan

## Overview

Build `dotfill-wrapper-example` as a public-safe, generic sample wrapper for
`dotfill`. The repo should teach the wrapper package pattern:

```text
bundled config_common.toml
  -> synced into the resolved dotfill profile before config load
  -> optional config.toml starter seeded once
  -> delegated execution through dotfill.entrypoints.run_dotfill()
```

The sample must copy the wrapper pattern, not internal details. It uses
synthetic names only: profile `example`, script `example-dotfill`, identities
`WORK_EMAIL` and `WORK_USER`, token variable `EXAMPLE_API_TOKEN`, and placeholder
URLs under `example.invalid` or `example.com`.

Related design material:

- planned public design doc: `dev/docs/design-specification.md`

## Phase 1 - Package and wrapper runtime

- [x] WRAP-01 Update package metadata in `pyproject.toml` for a public sample wrapper: useful description, `dotfill>=1.2.0` runtime dependency, pytest dev dependency, and console script `example-dotfill = "dotfill_wrapper_example:main"`.
- [x] WRAP-02 Replace the hello-world module with a wrapper entrypoint that calls `run_dotfill(locked_profile="example", program_name="example-dotfill", before_config_load=...)`.
- [x] WRAP-03 Implement `_sync_common_for_context(ctx)` to copy bundled `config_common.toml` to `ctx.common_config_path` before dotfill loads config, using byte comparison and atomic temp-file replacement.
- [x] WRAP-04 Implement `_seed_user_config_for_context(ctx)` to copy bundled `config_user_template.toml` to `ctx.user_config_path` only when no user config exists.
- [x] WRAP-05 Keep wrapper code limited to path preparation and delegation; do not import dotfill internals beyond stable wrapper-facing APIs.

## Phase 2 - Synthetic bundled configuration

- [x] CFG-01 Add `src/dotfill_wrapper_example/config_common.toml` with `version = 1`, `name = "example"`, a default target `.env`, synthetic identities, derived variables, one example service, and one import alias.
- [x] CFG-02 Use only public-safe placeholder values: no real service hosts, no real service token names, and no token test URL that receives real credentials during experimentation.
- [x] CFG-03 Configure service URLs as non-functional placeholders such as `https://example.invalid/account/tokens` and `https://api.example.invalid/me`.
- [x] CFG-04 Add `src/dotfill_wrapper_example/config_user_template.toml` with active content limited to `version = 1` and commented examples for disabling services, overriding target `.env`, adding import aliases, adding identities/derived variables, and adding services.
- [x] CFG-05 Ensure bundled TOML examples use currently supported dotfill schema fields and service icon keys.

## Phase 3 - Documentation

- [x] DOC-01 Write `README.md` as the main user-facing artifact explaining what a wrapper is and why wrapper packages are useful.
- [x] DOC-02 Explain the managed/user-owned split: `config_common.toml` is overwritten by wrapper updates; `config.toml` is seeded once and then never modified by the wrapper.
- [x] DOC-03 Document install and usage examples for `example-dotfill`, including `status`, `config path`, `config open`, `--config-root`, and `--env-path`.
- [x] DOC-04 Document customization examples for `enabled = false`, target `.env` overrides, identities, derived variables, services, and import aliases.
- [x] DOC-05 Clearly state that configured service URLs are placeholders and service tests are not expected to pass until a wrapper author replaces them.
- [x] DOC-06 Document how to verify package data is included in the built wheel.
- [x] DOC-07 Add `dev/docs/design-specification.md` for maintainers and agents, covering wrapper responsibilities, public-safety constraints, runtime flow, config layering, and test expectations.
- [x] DOC-08 Update `../dotfill/README.md` to reference the public wrapper example repo at `https://github.com/omasoud/dotfill-wrapper-example`.

## Phase 4 - Tests and verification

- [x] TEST-01 Add tests proving bundled `config_common.toml` and `config_user_template.toml` are readable through `importlib.resources`.
- [x] TEST-02 Add tests proving `config_common.toml` sync creates the file on first run and creates missing parent directories.
- [x] TEST-03 Add tests proving sync is idempotent when on-disk bytes already match bundled bytes.
- [x] TEST-04 Add tests proving diverged on-disk `config_common.toml` is replaced with bundled content.
- [x] TEST-05 Add tests proving sync never creates, modifies, or deletes user-owned `config.toml`.
- [x] TEST-06 Add tests proving user config seeding creates the template once and never overwrites an existing or empty `config.toml`.
- [x] TEST-07 Add tests proving `main()` delegates to `run_dotfill` with the locked `example` profile, the `example-dotfill` program name, and the before-load hook.
- [x] TEST-08 Add tests proving the bundled template parses as an overlay whose active content is only `version = 1`.
- [x] TEST-09 Run the focused test suite with `uv run pytest`.
- [x] TEST-10 Run `uv build` and inspect the wheel to confirm both TOML resources are included.
- [x] TEST-11 Smoke-test the console script against a temporary config root, confirming `example-dotfill --config-root <tmp> config path --common` resolves the example profile common config path.

## Acceptance criteria

- `example-dotfill` always resolves the locked `example` profile unless dotfill rejects a conflicting CLI or environment profile.
- The wrapper syncs managed config before dotfill loads TOML.
- The wrapper seeds `config.toml` once but never overwrites user edits.
- README readers can understand and adapt the wrapper without seeing internal values.
- The built wheel includes both bundled TOML resources.
- Tests cover package resources, sync behavior, user-config safety, seeding, and entrypoint delegation.
