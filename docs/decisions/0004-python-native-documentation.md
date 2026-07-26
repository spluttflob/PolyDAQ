# 0004: Use Python-native docstrings and a minimal Sphinx site

## Status

Accepted

## Context

PolyDAQ has an academic maintenance audience and benefits from unusually explicit
source documentation. The firmware already uses Doxygen, but Python tooling works
best with native docstrings.

## Decision

Python source uses PEP 257-style docstrings, type hints, and explanatory comments.
A minimal Sphinx/MyST configuration may generate user, developer, and API pages.
Documentation infrastructure must remain optional for running and testing PolyDAQ.

## Consequences

Source help works in editors and `help()`. GitHub Pages can be added later without
reformatting the documentation. Building docs may use non-runtime development tools.
