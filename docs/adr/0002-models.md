# 2. Manually maintained models

**Status:** accepted

## Context

Polar publishes a Swagger 2.0 specification of v4 with about 350 definitions. Generating the models
in the build was considered, but:

- The specification has repeated definitions (five variants of training background), unwieldy names
  (`domainstrainingsessionPhysicalInformationSex`) and mistakes, see
  [API coverage](../coverage.md#differences-between-polars-documentation-and-the-api).
- Common generators need a conversion to OpenAPI 3 and do not produce enums that accept new values.
- The specification is covered by Polar's API agreement, which does not permit its redistribution
  (section 2.2). It can therefore not be part of this repository. The agreement also restricts
  automated access to Polar's websites, so CI must not download it.

## Decision

The models are ordinary, manually maintained source code. Their first version was derived from the
specification with a throwaway script. Names were chosen by hand, and all descriptions are our own.
`scripts/check_spec.py` compares models and operations with a manually downloaded specification.

Conventions:

- Only the date or start time that identifies a record is required. All other fields are optional,
  even if the specification requires them: the API omits many of them, and apparently does so for
  zero and `false` in general. `None` means "not sent". The SDK does not replace it with a guess.
- Wrapper objects that the specification documents but the API omits are accepted in both forms. A
  response without any known field is an error, never an empty result.
- Lists are never `None`. `model_fields_set` tells whether the API sent them.
- Identifiers are strings, because the API sends the same IDs as text and as numbers.
- Quantities keep the unit and name of the API (`duration_millis`).
- Durations such as `"300s"` become `timedelta`. Timestamps documented as UTC are always aware;
  local timestamps stay naive, as the API usually sends no offset.
- Unknown fields and enum values are preserved.
- Models can be restored from their own JSON. NaN and infinity are written as strings, because JSON
  has no such numbers and `null` would lose them.

## Consequences

- API changes have to be adopted manually, but the script lists them.
- Users of a type checker have to handle `None` for nearly every field.
