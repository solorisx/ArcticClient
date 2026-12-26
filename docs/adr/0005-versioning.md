# 5. Public API and versioning

**Status:** accepted

## Decision

The project follows Semantic Versioning. Public are all names exported by `arcticlink`,
`arcticlink.models`, `.errors`, `.features` and `.oauth`, and the public attributes of
the client. Modules starting with an underscore are private.

Not considered breaking:

- new fields, enum members, optional parameters and exception subclasses;
- corrections of models that do not match the behaviour of the API.

Before 1.0, minor versions may contain breaking changes, which the changelog points out. 1.0 requires
that the live tests have passed. A Python version is dropped only in a minor or major release, and
not before its end of life.

The version in `pyproject.toml` is authoritative. The release workflow compares it with the tag.
