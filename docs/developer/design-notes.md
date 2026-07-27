# PolyDAQ Design Notes

## Purpose

PolyDAQ is being modernized incrementally. The established laboratory workflow and scientific behavior are preserved while implementation responsibilities are separated so the software can survive future Raspberry Pi OS, Qt, plotting, and hardware changes.

## Requirements versus rationale

The behavior inventory records **what** PolyDAQ must do. This document records **why** the modernized code is organized as it is. Significant decisions also receive a short architectural decision record in [`decisions/`](decisions/).

## Design principles

1. Preserve user-visible behavior unless a change is explicitly approved.
2. Keep Qt out of configuration, calibration, acquisition, hardware, and file-writing modules.
3. Communicate with hardware only through a device and transport boundary.
4. Make the simulator exercise the same text protocol boundary as real hardware.
5. Keep production deployment compatible with Raspberry Pi OS system Python and apt packages.
6. Prefer ordinary, inspectable Python data over hidden global state.
7. Make channel and plot layouts data-driven rather than fixed in GUI callback code.

## Stage 2 acquisition design

`AcquisitionSession` is synchronous and deterministic. It owns run state, selected channels, elapsed time, acquired samples, errors, auto-stop behavior, and an optional output sink. It does not own a thread or GUI timer.

`AcquisitionRunner` is a thin scheduler that can run a session in a background thread. A future Qt adapter may instead call `acquire_once()` from a Qt timer. This prevents timing policy from becoming inseparable from acquisition behavior.

`CsvDataWriter` implements the current CSV contract behind a small sink interface. Future output formats can be added without changing acquisition or GUI code.

`SimulatedTextTransport` behaves at the current serial text-protocol boundary. The application therefore tests command encoding, response parsing, calibration, acquisition, and file output together. It also supports injected malformed responses for error testing.

## Architectural constraints

- Do not perform serial reads directly in widgets.
- Do not store calibration equations in GUI classes.
- Do not make configuration import Qt.
- Do not make the simulator inject calibrated floating-point readings above the device boundary.
- Do not require a production virtual environment or user-facing pip commands.
- Do not silently preserve known legacy defects when their intended behavior is clear and testable.

## Deferred work

The firmware binary packet protocol remains a future enhancement. It should be introduced as another device/protocol adapter, not as a rewrite of acquisition, plotting, or GUI code.

## Stage 4 application composition

The main window is a view, not the composition root. `PolyDAQApplication`
constructs the configuration, controller, and window. The controller owns the
runtime acquisition objects and exposes operations expressed in application
terms: start, acquire one sample, and stop.

The GUI may enumerate and select device endpoints, but it does not construct
serial transports, parse firmware responses, calibrate readings, or write CSV
records. This boundary is intended to remain stable when a future binary
protocol is introduced.

PolyDAQ source code is written as idiomatic Python for maintainers who are
reasonably proficient in Python. Accessibility for non-programmer users is
provided through the GUI, configuration, and user documentation rather than by
imitating MATLAB or retaining numbered callback structures.


## Stage 4B configuration-driven GUI components

A channel is represented in the GUI by one `ChannelRow` object rather than by
several unrelated widgets stored in parallel dictionaries.  The
`ChannelControlPanel` creates rows by iterating the configured channel
definitions, applies recording lock state to the collection, and returns edited
immutable channel definitions for acquisition.

`PlotArea` similarly owns the configured live plot widgets and routes complete
sample maps to them.  This is intentionally a small abstraction: its primary
purpose is to keep the eventual plotting-library replacement local rather than
allowing backend details to spread through `MainWindow`.

The source remains idiomatic Python.  Configuration order is preserved, but no
implementation logic depends on user-facing names such as `T1` or on one-based
numbering conventions.
