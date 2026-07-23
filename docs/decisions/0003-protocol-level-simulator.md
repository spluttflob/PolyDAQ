# 0003: Simulate at the serial text-protocol boundary

## Status

Accepted

## Context

A simulator that directly supplies calibrated values would not test command encoding, response parsing, or device error handling.

## Decision

The simulator implements the same transport operations used by the real serial adapter and interprets firmware text commands.

## Consequences

Most of the system can be tested without Raspberry Pi hardware, including malformed responses and disconnect behavior. The simulator remains replaceable by real serial transport.
