"""Compare the SDK with Polar's Swagger specification.

Download the specification yourself from the "Development resources" section of
https://www.polar.com/polar-api-v4/ and pass its path::

    uv run python scripts/check_spec.py swagger.yaml

The file is not part of this repository because Polar's API agreement does not permit its
redistribution. See ``docs/adr/0002-models.md``.
"""

import datetime as dt
import sys
from pathlib import Path
from types import NoneType, UnionType
from typing import Annotated, Any, Union, get_args, get_origin

import yaml

from arcticlink._operations import ALL_OPERATIONS, Operation
from arcticlink.models import OpenEnum, ResponseModel

COMPATIBLE: dict[str, set[type]] = {
    "string": {str, dt.datetime, dt.date, dt.time, dt.timedelta},
    "string:uint64": {str, int},
    "string:date-time": {dt.datetime},
    "integer": {int, float, str},  # str: identifiers, float: see docs/adr/0002-models.md
    "number": {float},
    "boolean": {bool},
}


class Checker:
    """Walks specification and models in parallel."""

    def __init__(self, spec: dict[str, Any]) -> None:
        """Remember the specification."""
        self.spec = spec
        self.problems: list[str] = []
        self.checked = 0
        self._seen: set[tuple[str, type]] = set()

    def run(self) -> None:
        """Check all operations."""
        documented = {path: item["get"] for path, item in self.spec["paths"].items()}
        for path, item in self.spec["paths"].items():
            self._expect(set(item) == {"get"}, f"{path}: methods other than GET")
        implemented = {operation.path: operation for operation in ALL_OPERATIONS}
        for path in documented.keys() ^ implemented.keys():
            self.problems.append(f"{path}: only in {'spec' if path in documented else 'SDK'}")
        for path in documented.keys() & implemented.keys():
            self._operation(documented[path], implemented[path])

    def _expect(self, condition: bool, problem: str) -> None:
        if not condition:
            self.problems.append(problem)

    def _operation(self, spec: dict[str, Any], operation: Operation[Any]) -> None:
        scopes = [scope for entry in spec.get("security") or [] for scope in entry["OAuth2"]]
        expected = [operation.scope.value] if operation.scope else []
        self._expect(scopes == expected, f"{operation.path}: scopes {scopes}")
        if operation.response_model is not NoneType:
            schema = spec["responses"]["200"]["schema"]
            self._type(schema, operation.response_model, operation.path)

    def _type(self, schema: dict[str, Any], annotation: Any, where: str) -> None:  # noqa: ANN401
        annotation = _strip(annotation)
        if "$ref" in schema:
            name = schema["$ref"].rsplit("/", 1)[-1]
            definition = self.spec["definitions"][name]
            if get_origin(annotation) is list:  # ItemOrItems
                annotation = _strip(get_args(annotation)[0])
            if (name, annotation) in self._seen:
                return
            self._seen.add((name, annotation))
            self.checked += 1
            if "enum" in definition:
                self._enum(definition, annotation, name)
            else:
                self._model(definition, annotation, name)
        elif schema["type"] == "array":
            if get_origin(annotation) is not list:
                self.problems.append(f"{where}: expected a list, not {annotation}")
                return
            self._type(schema["items"], get_args(annotation)[0], where)
        elif schema["type"] == "object":
            self._type(schema["additionalProperties"], get_args(annotation)[1], where)
        else:
            key = f"{schema['type']}:{schema.get('format', '')}"
            allowed = COMPATIBLE.get(key) or COMPATIBLE[schema["type"]]
            self._expect(annotation in allowed, f"{where}: {annotation} does not fit {key}")

    def _enum(self, definition: dict[str, Any], annotation: Any, name: str) -> None:  # noqa: ANN401
        if not (isinstance(annotation, type) and issubclass(annotation, OpenEnum)):
            self.problems.append(f"{name}: expected an enum, not {annotation}")
            return
        difference = set(definition["enum"]) ^ {member.value for member in annotation}
        self._expect(not difference, f"{name}: values differ: {sorted(difference)}")

    def _model(self, definition: dict[str, Any], annotation: Any, name: str) -> None:  # noqa: ANN401
        if not (isinstance(annotation, type) and issubclass(annotation, ResponseModel)):
            self.problems.append(f"{name}: expected a model, not {annotation}")
            return
        properties = definition.get("properties", {})
        fields = {field.alias: field for field in annotation.model_fields.values()}
        difference = set(properties) ^ fields.keys()
        self._expect(not difference, f"{name}: fields differ: {sorted(map(str, difference))}")
        # The API omits fields that are documented as required, so the SDK requires only a few.
        required = {str(alias) for alias, field in fields.items() if field.is_required()}
        undocumented = required - set(definition.get("required") or [])
        self._expect(not undocumented, f"{name}: not required: {sorted(undocumented)}")
        for key in properties.keys() & fields.keys():
            self._type(properties[key], fields[key].annotation, f"{name}.{key}")


def _strip(annotation: Any) -> Any:  # noqa: ANN401
    """Remove ``Annotated`` and ``None``."""
    origin = get_origin(annotation)
    if origin is Annotated:
        return _strip(get_args(annotation)[0])
    if origin in (Union, UnionType):
        (inner,) = (arg for arg in get_args(annotation) if arg is not NoneType)
        return _strip(inner)
    return annotation


def main() -> int:
    """Print all differences."""
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    checker = Checker(yaml.safe_load(Path(sys.argv[1]).read_text(encoding="utf-8")))
    checker.run()
    for problem in sorted(checker.problems):
        print(problem)
    print(f"{checker.checked} definitions checked, {len(checker.problems)} differences")
    return 1 if checker.problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
