# Contributing

Install [uv](https://docs.astral.sh/uv/), then:

```shell
uv sync
uv run ruff format
uv run ruff check
uv run pyright
uv run pytest --cov
```

## Rules

- **Edit `_async`, never `_sync`.** Run `uv run python scripts/generate_sync.py` afterwards. This
  applies to `src` and `tests`. CI fails if the generated files are outdated.
- Implement only what Polar's v4 documentation describes, and update `docs/coverage.md`.
- Do not commit real credentials or activity data. All fixtures are synthetic.
- Do not commit Polar's specification or copy its texts, see [ADR 2](docs/adr/0002-models.md).
- Add user-visible changes to `CHANGELOG.md`.

## Checking the models against the specification

Download `swagger.yaml` from the "Development resources" section of
[Polar's documentation](https://www.polar.com/polar-api-v4/) and run:

```shell
uv run python scripts/check_spec.py swagger.yaml
```

It reports every operation, scope, field, type and enum value that differs.

## Live tests

They are read-only, and skipped unless you provide an access token:

```shell
POLAR_ACCESS_TOKEN=... POLAR_LIVE_DATE=2026-03-02 uv run pytest tests/live
```

## Documentation

```shell
uv run --group docs mkdocs serve
```

`scripts/check_docs.py` verifies that the built site describes every field and enum member:

```shell
uv run --group docs mkdocs build
uv run python scripts/check_docs.py site
```

## Releasing

1. Set the version in `pyproject.toml`, run `uv lock` and date the changelog entry.
2. Merge, then push the tag: `git tag v1.2.3 && git push origin v1.2.3`.
3. The release workflow checks the tag and runs CI, which builds the package once and tests the
   resulting files. After approval of the `pypi` environment, it publishes those same files.

Before the first release, a maintainer has to:

- run the live tests;
- create the GitHub environment `pypi` with required reviewers;
- register a *pending publisher* on PyPI for this repository, workflow `release.yml` and
  environment `pypi`;
- enable private vulnerability reporting in the repository settings.
