# 0002: Isolate the current firmware text protocol

## Status

Accepted

## Context

Current firmware implements a one-character text command protocol. A binary packet design exists but is not implemented.

## Decision

The first modernized release will retain the text protocol behind device and transport interfaces. Application code consumes typed readings and explicit errors rather than raw serial strings.

## Consequences

No firmware change is required for initial deployment. A future binary adapter can be added without redesigning the GUI or acquisition service.
