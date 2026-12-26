# arcticlink 0.1.0 release plan

Reviewed at commit `b333564`. Use this as a temporary checklist in the repository root.
Keep detailed security reports and private account data out of this file. Follow `SECURITY.md`
for private reporting.

## Working agreement

Pick one unchecked task, read its linked files and relevant ADRs, and reproduce the behavior
before changing code. Add a failing test where applicable, implement the smallest fix, then
run the checks below. Keep unrelated refactors separate. For generated code, edit only
`src/arcticlink/_async/` and `tests/_async/`, then regenerate their synchronous counterparts.
Update the changelog for user-visible changes. Mark a task complete when the acceptance criteria
pass and record the tests or PR beside it.

## Before the first beta

### 1. Release pipeline

- [x] Add CI, release automation, Dependabot and baseline ignore rules in `b333564`.
- [x] **Publish the distributions that CI actually tested.** In
  [ci.yml](.github/workflows/ci.yml) and [release.yml](.github/workflows/release.yml),
  build one wheel and one source archive for the tag. Run Twine and both clean-install
  smoke tests on those files, then pass the same files to the publishing job. Keep tag
  validation, release builds without a dependency cache, environment approval and the
  publish job's isolated OIDC permission. A mismatched tag or a failed check must prevent
  publication. Verify workflow syntax and inspect the artifact path without publishing.
  *Done:* `test_release_publishes_the_tested_distributions` and `test_release_is_gated` in
  `tests/test_project.py`; `actionlint` reports nothing. A hosted run is still outstanding.
- [x] **Check ignored file names.** In [.gitignore](.gitignore), cover the actual local
  token and specification filenames, including `token.json` and `swagger.yml` if used.
  Keep a sanitized `.env.example` trackable if one is introduced. Use `git check-ignore -v`
  to verify examples and confirm that test fixtures remain trackable.
  *Done:* `test_private_files_are_ignored` and `test_public_files_are_not_ignored` in
  `tests/test_project.py`.

### 2. Authentication and privacy

- [x] **Review exception output privately.** Cover [HTTP errors](src/arcticlink/_http.py)
  and [OAuth errors](src/arcticlink/oauth.py) with synthetic data. Default exception text,
  repr and SDK logs must exclude sensitive values. Preserve status, path and useful
  structured diagnostics. Document which attributes may contain untrusted data.
  *Done:* `test_api_message_is_only_an_attribute`,
  `test_unexpected_keys_are_not_part_of_the_message`,
  `test_token_that_does_not_fit_into_a_header` and
  `test_unknown_oauth_error_is_not_part_of_the_message` in `tests/_async/`, and
  `test_unknown_callback_error_is_not_part_of_the_message` in `tests/test_oauth.py`.
- [x] **Protect rotated tokens.** In [async auth](src/arcticlink/_async/auth.py), simulate
  cancellation during a delayed store write after a successful refresh. Verify that the
  replacement is saved under the existing lock with a bounded wait, cancellation propagates,
  and a failed save is observable. Preserve single-refresh behavior and never retry a token POST.
  Cover asyncio and Trio, and keep the sync generator working.
  *Done:* `tests/test_token_save.py`, including cancellation by asyncio itself and by the
  store.
- [x] **Validate token and callback inputs.** In [oauth.py](src/arcticlink/oauth.py),
  handle naive expirations during validation, reject conflicting or duplicate callback
  parameters, and reject unsupported token types before making a data request. Test
  persisted-token round trips, ordinary callbacks, rejected state and valid Bearer casing.
  *Done:* the token and callback tests in `tests/test_oauth.py`.

### 3. Data integrity

- [x] **Stop cyclic pagination.** In [resources.py](src/arcticlink/_async/resources.py),
  remember the cursors for each telemetry iteration. Cover all three iterators. For
  responses returning A, B, A, raise `ResponseValidationError` before requesting A again.
  Keep empty terminal pages, ordinary pagination and early termination working.
  *Done:* `test_cyclic_pagination_is_reported`, `test_telemetry_pagination`,
  `test_iterations_remember_page_tokens_separately` and
  `test_telemetry_iteration_can_stop_early` in `tests/_async/test_resources.py`.
- [x] **Detect unknown response shapes.** Review [the base model](src/arcticlink/models/_base.py)
  and the account, device, sport catalogue, route and three telemetry response types.
  Test a nonempty object containing only an unfamiliar field across all JSON operations.
  Reject unrecognizable data at the response boundary. Preserve extra fields, documented
  and observed wrapper variants, and legitimate empty responses. Verify the alternate
  temperature key preserves sibling fields.
  *Done:* `test_unknown_structure_is_rejected`, `test_unknown_content_of_wrapper_is_rejected`,
  `test_empty_response_is_accepted`, `test_additional_fields_are_accepted` and
  `test_alternative_key_keeps_other_fields` in `tests/test_models.py`.
- [x] **Make serialization predictable.** After the wrapper fix, test all 23 fixtures with
  `model_dump_json()` followed by `model_validate_json()`, with and without aliases.
  Preserve account and route nesting, continuous samples, durations and non-finite
  sample values. Compare actual values as well as serialized shape. Handle NaN explicitly.
  *Done:* `test_serialization_round_trip`, `test_serialization_of_non_finite_samples` and
  `test_serialization_of_durations` in `tests/test_models.py`.

### 4. Developer experience

- [x] **Fix the quick start and examples.** In [README.md](README.md), request the scope
  used by the account example, pass a token string or provider to the data client,
  add missing imports, close HTTP clients and correct the OAuth exception hierarchy.
  Exercise the examples against a mock transport with no real credentials.
  *Done:* `tests/test_readme.py` runs every example of the README on its own.
- [x] **Expose fields and enum members in the reference.** In [mkdocs.yml](mkdocs.yml),
  try `show_if_no_docstring: true` under the Python handler's options. Replace literal
  Sphinx roles with supported Markdown references. Build the site and verify representative
  model fields, scopes and feature names in the HTML. At the reviewed commit the expected
  totals are 983 fields, 17 scopes and 28 feature members. Derive future checks from the
  models so additions do not break a fixed count.
  *Done:* `scripts/check_docs.py`, which the `docs` job of CI runs.

## Verification

Run the relevant checks for each change and the full set before a release.

```sh
uv run --locked python scripts/generate_sync.py --check
uv run --locked ruff format --check
uv run --locked ruff check
uv run --locked pyright
uv run --locked pytest -m "not live" --cov
uv run --locked --group docs mkdocs build --strict
uv run --locked python scripts/check_docs.py site
uv build
uvx twine check --strict dist/*
```

Regenerate with `uv run --locked python scripts/generate_sync.py` after changing async source
or tests. Run the lowest-dependency job in an isolated checkout because it can rewrite the lockfile.

## Maintainer release checks

- [ ] Confirm a hosted CI run succeeds on the release commit.
- [ ] Verify protected tags, the GitHub `pypi` environment, required reviewers, PyPI
  Trusted Publishing and private vulnerability reporting.
- [ ] Run the authorized live checks in [CONTRIBUTING.md](CONTRIBUTING.md) and review every
  skipped operation. Keep credentials and health data private. Record any remaining gaps
  in [API coverage](docs/coverage.md).
- [ ] Finalize the version, lockfile, dated changelog and installation instructions.

## Follow-up candidates

Open individual issues for remaining work that will outlive this release. Consider public type
completeness on an installed wheel, broader model fixtures, specification checker coverage,
stricter live-test skip conditions, and evaluating a syntax-aware sync generator.
Retire this file once release work is complete.
