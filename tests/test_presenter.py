"""Tests for configuration-driven GUI presentation models."""
from polydaq.config.default import build_default_config
from polydaq.gui.presenter import build_main_window_model


def test_default_configuration_generates_all_channel_rows():
    """The GUI model must include every configured channel exactly once."""
    model = build_main_window_model(build_default_config())
    assert [row.command for row in model.channel_rows] == ["9", "8", "7", "6", "A", "B", "E", "F"]


def test_plot_membership_is_derived_from_configuration():
    """Plot panels must retain configured channel groupings and axis ranges."""
    model = build_main_window_model(build_default_config())
    assert model.plot_panels[0].channel_commands == ("9", "8", "7", "6")
    assert model.plot_panels[1].y_min == -10.0
    assert model.plot_panels[2].x_label == "Time (s)"
