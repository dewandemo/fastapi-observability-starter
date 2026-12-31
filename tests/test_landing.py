"""Tests for deployment metadata on the landing page."""

from datetime import datetime, timezone

import pytest


@pytest.mark.parametrize(
    "raw",
    ["-1", "not-a-timestamp", "253402300800000", "100000000000000000000", "9" * 400],
    ids=["negative", "non-numeric", "past-year-9999", "os-range", "float-overflow"],
)
def test_landing_displays_unknown_for_invalid_deployment_timestamp(client, monkeypatch, raw):
    monkeypatch.setenv("HARNESS_DEPLOYED_AT", raw)

    response = client.get("/")

    assert response.status_code == 200
    assert "<dt>Deployed</dt><dd>unknown</dd>" in response.text


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("1738237072505", "2025-01-30 11:37 UTC"), ("0", "1970-01-01 00:00 UTC")],
    ids=["harness-milliseconds", "epoch"],
)
def test_landing_formats_valid_deployment_timestamp(client, monkeypatch, raw, expected):
    monkeypatch.setenv("HARNESS_DEPLOYED_AT", raw)

    response = client.get("/")

    assert response.status_code == 200
    assert f"<dt>Deployed</dt><dd>{expected}</dd>" in response.text


@pytest.mark.parametrize("raw", [None, ""], ids=["unset", "empty"])
def test_landing_uses_current_time_without_deployment_timestamp(client, monkeypatch, raw):
    if raw is None:
        monkeypatch.delenv("HARNESS_DEPLOYED_AT", raising=False)
    else:
        monkeypatch.setenv("HARNESS_DEPLOYED_AT", raw)

    before = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    response = client.get("/")
    after = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    assert response.status_code == 200
    assert any(f"<dt>Deployed</dt><dd>{value}</dd>" in response.text for value in (before, after))
