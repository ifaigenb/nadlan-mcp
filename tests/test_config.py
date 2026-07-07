"""Tests for configuration loading, validation, and global state."""

import pytest

from nadlan_mcp.config import GovmapConfig, get_config, reset_config, set_config


@pytest.fixture(autouse=True)
def reset_global_config():
    """Keep module-level configuration isolated between tests."""
    reset_config()
    yield
    reset_config()


def test_config_reads_environment_values(monkeypatch):
    """Environment variables override defaults and preserve their intended types."""
    monkeypatch.setenv("GOVMAP_DEFAULT_RADIUS", "125")
    monkeypatch.setenv("GOVMAP_REQUESTS_PER_SECOND", "2.5")
    monkeypatch.setenv("ANALYSIS_OUTLIER_METHOD", "percent")
    monkeypatch.setenv("ANALYSIS_USE_PERCENTAGE_BACKUP", "false")
    monkeypatch.setenv("TOOL_GET_DEALS_BY_RADIUS_ENABLED", "true")

    config = GovmapConfig()

    assert config.default_radius_meters == 125
    assert config.requests_per_second == 2.5
    assert config.analysis_outlier_method == "percent"
    assert config.analysis_use_percentage_backup is False
    assert config.tool_get_deals_by_radius_enabled is True


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"connect_timeout": 0}, "connect_timeout must be positive"),
        ({"retry_min_wait": 2, "retry_max_wait": 1}, "retry_max_wait must be >= retry_min_wait"),
        ({"analysis_outlier_method": "invalid"}, "analysis_outlier_method must be one of"),
        (
            {"analysis_percentage_threshold": 1},
            "analysis_percentage_threshold must be between 0 and 1",
        ),
        (
            {"analysis_price_per_sqm_min": 10_000, "analysis_price_per_sqm_max": 10_000},
            "analysis_price_per_sqm_max must be > analysis_price_per_sqm_min",
        ),
    ],
)
def test_config_rejects_invalid_values(kwargs, message):
    """Invalid configuration fails at startup with an actionable error."""
    with pytest.raises(ValueError, match=message):
        GovmapConfig(**kwargs)


def test_global_config_can_be_set_and_reset():
    """The global configuration cache can be overridden and safely reset."""
    configured = GovmapConfig(default_deal_limit=25)

    set_config(configured)
    assert get_config() is configured

    reset_config()
    assert get_config() is not configured
    assert get_config().default_deal_limit == 100
