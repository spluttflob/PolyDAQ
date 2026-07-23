# 0001: Use system Python for production deployment

## Status

Accepted

## Context

PolyDAQ users are not expected to manage Python environments. Raspberry Pi OS manages Python packages through apt and protects its system interpreter from system-level pip changes.

## Decision

Production PolyDAQ will run with Raspberry Pi OS system Python and apt-provided runtime dependencies. Development may use virtual environments.

## Consequences

Runtime library choices must be available through apt or packaged transparently in the PolyDAQ Debian package. Users will not activate a virtual environment or run pip.
