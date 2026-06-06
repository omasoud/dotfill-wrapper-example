# dotfill-wrapper-example

`dotfill-wrapper-example` is a public sample wrapper package for
[`dotfill`](https://github.com/omasoud/dotfill).

Generic `dotfill` ships with no services, identities, domains, token names, or
import aliases. A wrapper package supplies those definitions, keeps a managed
baseline config in sync, and then launches dotfill through its stable Python
entrypoint.

This repo is intentionally synthetic and it does not contain real service URLs,
real domains, or real token names.

Most readers should not install this repo as-is. Use it as a starting point for
your own wrapper, replace the placeholder config with your real organization or
team config, then install your customized wrapper.

## When To Use A Wrapper

Use a wrapper when you want to bake in default dotfill configuration for other
people. For example, a team wrapper can predefine shared services, token
variable names, identity rules, import aliases, and a locked profile so each
teammate can install one command instead of hand-writing the same TOML.

If you are using dotfill only for yourself, you usually do not need a wrapper.
Install `dotfill` directly and create your own `config.toml`, profiles, services,
identities, and aliases in your normal dotfill config directory.

## Use This Template

Clone or fork the repo into your own wrapper project:

```powershell
git clone https://github.com/omasoud/dotfill-wrapper-example my-dotfill-wrapper
cd my-dotfill-wrapper
```

Then customize the wrapper identity:

- rename the package, project metadata, repository URLs, and console script in
  `pyproject.toml`;
- rename the Python import package if you do not want to keep
  `dotfill_wrapper_example`;
- change `PROFILE_NAME` and `program_name` in
  `src/dotfill_wrapper_example/__init__.py`;
- replace `src/dotfill_wrapper_example/config_common.toml` with your managed
  baseline config;
- adjust `src/dotfill_wrapper_example/config_user_template.toml` to show the
  overrides your users are likely to need;
- update tests and docs to use your wrapper names.

Keep the sample's core pattern: sync managed `config_common.toml`, seed
user-owned `config.toml` only once, and delegate to
`dotfill.entrypoints.run_dotfill()`.

## Run Locally While Customizing

From the checkout:

```powershell
uv sync
uv run example-dotfill --config-root C:\tmp\dotfill-example config path --common
uv run example-dotfill --config-root C:\tmp\dotfill-example status
```

The temporary `--config-root` keeps experiments away from your normal dotfill
config directory. While this repo still uses the sample names, the command is
`example-dotfill`; after renaming, use your own script name.

## Install Your Customized Wrapper

After replacing the placeholder config with your own wrapper config, install
from the customized checkout:

```powershell
uv tool install .
```

Or install from your published wrapper repo:

```powershell
uv tool install git+https://github.com/<you>/<your-wrapper>
```

Installing this unmodified sample is useful only as a smoke test of the wrapper
mechanics. The bundled service URLs are placeholders.

## Command Usage

Once installed, the wrapper command behaves like dotfill with the wrapper's
locked profile:

```powershell
# Launch dotfill with the example profile
example-dotfill

# Print a status summary
example-dotfill status

# Show the example profile config directory
example-dotfill config path

# Show the managed common config path
example-dotfill config path --common

# Open the example profile config directory
example-dotfill config open

# Use a temporary config root while experimenting
example-dotfill --config-root C:\tmp\dotfill-example status

# Use a specific target .env file
example-dotfill --env-path C:\work\project\.env
```

The sample command locks dotfill to the `example` profile. Passing another
profile with `--profile` or `DOTFILL_PROFILE` is rejected by dotfill before TOML
loading. In your wrapper, change the profile and command names to match your
team.

## How It Works

On each run, `example-dotfill`:

1. Lets dotfill resolve the final config root and locked `example` profile.
2. Syncs the bundled `config_common.toml` into that resolved profile directory.
3. Seeds `config.toml` from `config_user_template.toml` only if no user config
   exists.
4. Delegates to `dotfill.entrypoints.run_dotfill()`.

The wrapper entrypoint is deliberately small:

```python
from dotfill.entrypoints import run_dotfill


def main() -> int:
    return run_dotfill(
        locked_profile="example",
        program_name="example-dotfill",
        before_config_load=_before_config_load,
    )
```

`before_config_load` is the important hook. It runs after dotfill has resolved
the config paths and before dotfill reads TOML, so the wrapper can prepare the
right profile directory without parsing command-line options itself.

## Managed vs User Config

The wrapper owns:

```text
config_common.toml
```

That file is a managed baseline. It is overwritten whenever the bundled wrapper
version changes or the on-disk file drifts from the bundled bytes.

The user owns:

```text
config.toml
```

The wrapper may create this file once from a starter template, but it never
modifies, overwrites, or deletes an existing `config.toml`. Put local overrides
there.

Both files must include:

```toml
version = 1
```

## Placeholder Services

The bundled service is intentionally non-functional:

```toml
[services.EXAMPLE_API]
display_name = "Example API"
token_var = "EXAMPLE_API_TOKEN"
token_url = "https://example.invalid/account/tokens"
test_url = "https://api.example.invalid/me"
icon = "key"
```

This example is for wrapper mechanics. The configured service URLs are
placeholders and are not expected to pass token tests. Replace them with real
internal service URLs only in your own wrapper.

## User Config Overrides

Wrapper authors customize the bundled `config_common.toml`. End users customize
their seeded `config.toml`.

Add user overrides to `config.toml`.

Disable an inherited service:

```toml
version = 1

[services.EXAMPLE_API]
enabled = false
```

Override the target `.env` path:

```toml
version = 1

[target]
default_env_path = "C:/work/project/.env"
```

Add an identity and a derived variable:

```toml
version = 1

[identities.TEAM_ID]
enabled = true
source = "literal"
value = "platform-team"

[derived.TEAM]
enabled = true
from_identity = "TEAM_ID"
```

Add a service:

```toml
version = 1

[services.MY_SERVICE]
enabled = true
display_name = "My Service"
token_var = "MY_SERVICE_API_TOKEN"
token_url = "https://my-service.example.com/profile/tokens"
test_url = "https://api.example.invalid/my-service/me"
icon = "key"

[services.MY_SERVICE.auth]
kind = "bearer"
```

Add an import alias:

```toml
version = 1

[import_aliases.MY_EXISTING_EXAMPLE_TOKEN]
enabled = true
target = "EXAMPLE_API_TOKEN"
```

See dotfill's
[`docs/config-schema.md`](https://github.com/omasoud/dotfill/blob/main/docs/config-schema.md)
for the full TOML schema.

## Package Data Check

Wrapper packages must include their bundled TOML files in the wheel.

```powershell
uv build
uv run python -m zipfile -l dist\dotfill_wrapper_example-0.1.0-py3-none-any.whl
```

Confirm the wheel contains:

```text
dotfill_wrapper_example/config_common.toml
dotfill_wrapper_example/config_user_template.toml
```

## Development

```powershell
uv sync
uv run pytest
uv build
```
