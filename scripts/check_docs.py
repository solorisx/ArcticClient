"""Check that the built documentation describes every public field and enum member.

Usage: ``python scripts/check_docs.py SITE``, where ``SITE`` is the output of ``mkdocs build``.
The expected names are derived from the code.
"""

import re
import sys
from collections.abc import Iterator
from enum import Enum
from pathlib import Path
from types import ModuleType

from arcticlink import errors, features, models, oauth

PAGES = {"models": models, "features": features, "auth": oauth, "errors": errors}


def expected_ids(module: ModuleType) -> Iterator[str]:
    """Yield the anchors of the fields and members of all public classes of a module."""
    for name, value in vars(module).items():
        if name.startswith("_") or not isinstance(value, type):
            continue
        # Skip imported names and the undocumented base classes of the models.
        if not value.__module__.startswith(module.__name__) or value.__module__.endswith("._base"):
            continue
        path = f"{value.__module__}.{value.__qualname__}"
        yield path
        if issubclass(value, Enum):
            yield from (f"{path}.{member}" for member in value.__members__)
        elif issubclass(value, oauth.Token | models.ResponseModel):
            yield from (f"{path}.{field}" for field in value.model_fields)


def main() -> int:
    """Print all problems and return the exit status."""
    site = Path(sys.argv[1])
    problems: list[str] = []
    for page, module in PAGES.items():
        html = (site / "reference" / page / "index.html").read_text(encoding="utf-8")
        actual = set(re.findall(r'\bid="([^"]+)"', html))
        expected = set(expected_ids(module))
        assert expected
        problems += [f"{page}: missing {name}" for name in sorted(expected - actual)]
        print(f"{page}: {len(expected & actual)} of {len(expected)} names documented")
    for path in sorted(site.rglob("*.html")):
        roles = set(re.findall(r":(?:attr|class|data|exc|func|meth|mod):", path.read_text("utf-8")))
        problems += [f"{path.relative_to(site)}: literal role {role}" for role in sorted(roles)]
    print(*problems[:50], sep="\n")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
