"""Tests for provider balance checks without network access."""

# pylint: disable=protected-access

from __future__ import annotations

from decimal import Decimal

from cli import credits as credits_cli


def test_kie_balance_converts_at_published_rate(monkeypatch):
    monkeypatch.setattr(
        credits_cli,
        "_request_json",
        lambda *_args, **_kwargs: {"code": 200, "data": 100},
    )

    result = credits_cli._kie("test-key")

    assert result.credits == Decimal(100)
    assert result.usd == Decimal("0.500")


def test_pixverse_balance_converts_credits_to_usd(monkeypatch):
    monkeypatch.setattr(
        credits_cli,
        "_request_json",
        lambda *_args, **_kwargs: {"ErrCode": 0, "Resp": {"credit_monthly": 100, "credit_package": 125}},
    )

    result = credits_cli._pixverse("test-key")

    assert result.provider == "pixverse"
    assert result.credits == Decimal(225)
    assert result.usd == Decimal(1)


def test_luma_balance_uses_reported_usd_per_credit_rate(monkeypatch):
    responses = iter([{"balance_credits": 120}, {"overage_rate": "0.025"}])
    monkeypatch.setattr(credits_cli, "_request_json", lambda *_args, **_kwargs: next(responses))

    result = credits_cli._luma("test-key")

    assert result.credits == Decimal(120)
    assert result.usd == Decimal("3.000")


def test_luma_unknown_conversion_remains_null(monkeypatch):
    responses = iter([{"balance_credits": 120}, {"overage_rate": None}])
    monkeypatch.setattr(credits_cli, "_request_json", lambda *_args, **_kwargs: next(responses))

    result = credits_cli._luma("test-key")

    assert result.credits == Decimal(120)
    assert result.usd is None


def test_vidlab_balance_uses_cents_and_usd(monkeypatch):
    monkeypatch.setattr(
        credits_cli,
        "_request_json",
        lambda *_args, **_kwargs: {"data": {"available_cents": 2500, "available_usd": 25}},
    )

    result = credits_cli._vidlab("test-key")

    assert result.credits == Decimal(2500)
    assert result.usd == Decimal(25)


def test_all_supported_providers_are_reported_when_unconfigured(monkeypatch, capsys):
    for _, key_name, _ in credits_cli.PROVIDER_CHECKS:
        monkeypatch.delenv(key_name, raising=False)

    balances, failures = credits_cli.check_all_providers()

    assert [balance.provider for balance in balances] == [
        "byteplus",
        "fal",
        "higgsfield",
        "kie",
        "luma",
        "pixverse",
        "runware",
        "seeapi",
        "vidlab",
    ]
    assert all(balance.credits is None and balance.usd is None for balance in balances)
    assert not failures
    assert "no documented API balance endpoint" in capsys.readouterr().err
