# dotfill-wrapper-example design specification

Status: Planned public sample wrapper

## Purpose

`dotfill-wrapper-example` is a thin public wrapper package around generic
`dotfill`. Its job is to teach wrapper mechanics with synthetic values, not to
provide a real service configuration.

The sample demonstrates:

- bundling managed `config_common.toml` content;
- optionally seeding a starter `config.toml`;
- preparing config files in `before_config_load`;
- launching dotfill through `dotfill.entrypoints.run_dotfill()`;
- locking a wrapper command to one profile with `locked_profile`.

## Public Safety

The repository must remain public-safe:

- no internal company names;
- no real identity domains;
- no real service hosts;
- no real service token variable names;
- no demo endpoint that receives real API tokens during experimentation.

The baseline service URLs use `example.invalid` placeholders and are not
expected to pass service tests.

## Package Responsibility

The wrapper provides:

- package metadata and the `example-dotfill` console script;
- a bundled `config_common.toml` managed baseline;
- a bundled `config_user_template.toml` starter overlay;
- idempotent sync of the managed baseline into the resolved dotfill config
  context;
- one-time seeding of user config when none exists;
- delegation to dotfill through the stable wrapper-facing entrypoint.

The wrapper does not provide:

- custom dotfill CLI parsing;
- custom service-test behavior;
- persistence outside dotfill's resolved config paths;
- direct imports of dotfill's Typer app or other internal CLI objects.

## Config Directory

The command uses:

```python
run_dotfill(
    locked_profile="example",
    program_name="example-dotfill",
    before_config_load=_before_config_load,
)
```

With the default config root, dotfill resolves the final directory as:

```text
<platform dotfill config root>/profiles/example/
```

The directory contains:

```text
config_common.toml   # managed by dotfill-wrapper-example
config.toml          # user-owned
```

Users may still pass `--config-root` for experimentation. The profile remains
locked to `example`.

## Runtime Flow

1. User runs `example-dotfill ...`.
2. `main()` calls `run_dotfill()` with `locked_profile="example"`.
3. Dotfill resolves the config context and validates any conflicting profile
   input.
4. Dotfill calls `_before_config_load(ctx)`.
5. The wrapper syncs bundled `config_common.toml` to `ctx.common_config_path`.
6. The wrapper seeds `config.toml` only if `ctx.user_config_path` is missing.
7. Dotfill loads TOML and continues normal CLI/UI execution.

## Config Layering

Dotfill loads:

```text
1. config_common.toml
2. config.toml
```

`config_common.toml` is a managed baseline and may be replaced by the wrapper.
`config.toml` is user-owned and must never be overwritten by the wrapper.

Users disable inherited services, identities, derived variables, or import
aliases with:

```toml
enabled = false
```

## Bundled Baseline

The sample baseline uses:

- profile name: `example`;
- identities: `WORK_EMAIL`, `WORK_USER`;
- derived variables: `WORK_EMAIL`, `WORK_USER`;
- service token variable: `EXAMPLE_API_TOKEN`;
- import alias: `EXAMPLE_TOKEN`;
- placeholder URLs under `example.invalid`.

The baseline should stay small. Additions should improve the wrapper teaching
story rather than model a real organization.

## Testing Expectations

Tests should cover:

- bundled TOML resource readability;
- first-run managed config sync;
- idempotent sync when bytes match;
- replacement of diverged managed config;
- user config safety during sync;
- one-time user config seeding;
- entrypoint delegation to `run_dotfill`;
- wheel inclusion of TOML resources through build verification.

## Acceptance Criteria

The project is complete when:

- `example-dotfill` runs through the stable dotfill wrapper API;
- the locked `example` profile is enforced by dotfill;
- managed and user-owned config responsibilities are documented and tested;
- README readers can adapt the sample into their own wrapper;
- no internal or real-token-test details are present;
- the built wheel includes both bundled TOML files.
