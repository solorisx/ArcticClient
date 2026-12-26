# 6. Name and licence

**Status:** accepted

*This is an engineering assessment, not legal advice.*

## Licence

The SDK was written independently and contains neither Polar's code nor its specification or texts.
Paths, field names and enum values are used because they are necessary for interoperability. The code
can therefore be published under the MIT licence, which Polar also uses for its v3 examples.
The direct dependencies are under MIT or BSD licences. `certifi`, which httpx uses, is under MPL 2.0.
None of them is bundled.

Users of the SDK need their own agreement with Polar. The MIT licence does not grant access to the
API.

## Name

Section 7.4 of Polar's API agreement forbids using Polar's marks or product names "as a trademark or
trade name" without written consent. Section 7.3 permits references that indicate interoperability.

The package is therefore called **`arcticlink`**, both on PyPI and as an import. Polar and AccessLink
appear only in descriptions, in the names of the client classes, which say which API they connect
to, and in the name of the GitHub repository. The README contains a disclaimer.

`arcticlink` was not taken on PyPI in December 2026. QuickLogic has used "ArcticLink" for a family of
semiconductor products. That is a different field, but no trademark search has been made.
