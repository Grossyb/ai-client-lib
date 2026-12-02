"""Check available provider credits and their known USD equivalents."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any, Callable
from urllib.parse import urlencode
from uuid import uuid4

import urllib3

HTTP = urllib3.PoolManager()
KIE_USD_PER_CREDIT = Decimal("0.005")


@dataclass(frozen=True)
class ProviderCredits:
    provider: str
    credits: Decimal | None
    usd: Decimal | None


class BalanceError(RuntimeError):
    """Raised when a provider balance response is invalid or unsuccessful."""


def _request_json(
    method: str,
    url: str,
    headers: dict[str, str],
    body: Any = None,
) -> Any:
    encoded_body = json.dumps(body).encode("utf-8") if body is not None else None
    response = HTTP.request(
        method,
        url,
        body=encoded_body,
        headers=headers,
        timeout=urllib3.Timeout(connect=5.0, read=20.0),
        retries=False,
    )
    try:
        payload = json.loads(response.data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise BalanceError(f"{method} {url} returned invalid JSON") from error
    if response.status >= 400:
        if isinstance(payload, dict):
            message = payload.get("message") or payload.get("msg") or payload.get("error") or ""
        else:
            message = ""
        raise BalanceError(f"{method} {url} failed with HTTP {response.status}: {message}")
    return payload


def _decimal(value: Any, field: str) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise BalanceError(f"provider response did not include a valid {field}")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError) as error:
        raise BalanceError(f"provider response did not include a valid {field}") from error
    if not amount.is_finite() or amount < 0:
        raise BalanceError(f"provider response included an invalid {field}: {value!r}")
    return amount


def _fal(key: str) -> ProviderCredits:
    url = f"https://api.fal.ai/v1/account/billing?{urlencode({'expand': 'credits'})}"
    payload = _request_json("GET", url, {"Authorization": f"Key {key}"})
    try:
        balance = payload["credits"]
        amount = _decimal(balance["current_balance"], "credits.current_balance")
    except (KeyError, TypeError) as error:
        raise BalanceError("fal response did not include credits.current_balance") from error
    currency = balance.get("currency")
    return ProviderCredits("fal", amount, amount if currency == "USD" else None)


def _kie(key: str) -> ProviderCredits:
    payload = _request_json(
        "GET",
        "https://api.kie.ai/api/v1/chat/credit",
        {"Authorization": f"Bearer {key}"},
    )
    if not isinstance(payload, dict) or str(payload.get("code")) != "200":
        raise BalanceError(f"KIE returned an unsuccessful response: {payload}")
    credit_balance = _decimal(payload.get("data"), "credit balance")
    return ProviderCredits("kie", credit_balance, credit_balance * KIE_USD_PER_CREDIT)


def _pixverse(key: str) -> ProviderCredits:
    payload = _request_json(
        "GET",
        "https://app-api.pixverse.ai/openapi/v2/account/balance",
        {"API-KEY": key, "Ai-trace-id": str(uuid4())},
    )
    if not isinstance(payload, dict) or payload.get("ErrCode") not in (0, "0"):
        raise BalanceError(f"PixVerse returned an unsuccessful response: {payload}")
    try:
        account = payload["Resp"]
        credit_balance = _decimal(account["credit_monthly"], "credit_monthly")
        credit_balance += _decimal(account["credit_package"], "credit_package")
    except (KeyError, TypeError) as error:
        raise BalanceError("PixVerse response did not include monthly and package credits") from error
    return ProviderCredits("pixverse", credit_balance, credit_balance / Decimal(225))


def _luma(key: str) -> ProviderCredits:
    headers = {"Authorization": f"Bearer {key}"}
    balance = _request_json("GET", "https://agents.lumalabs.ai/v1/credits", headers)
    if not isinstance(balance, dict):
        raise BalanceError("Luma response did not include a credit balance")
    credit_balance = _decimal(balance.get("balance_credits"), "balance_credits")
    usage = _request_json("GET", "https://agents.lumalabs.ai/v1/usage", headers)
    if not isinstance(usage, dict):
        raise BalanceError("Luma usage response was invalid")
    rate = usage.get("overage_rate")
    usd = credit_balance * _decimal(rate, "overage_rate") if rate is not None else None
    return ProviderCredits("luma", credit_balance, usd)


def _vidlab(key: str) -> ProviderCredits:
    payload = _request_json(
        "GET",
        "https://vidlab.ai/v1/balance",
        {"Authorization": f"Bearer {key}"},
    )
    try:
        balance = payload["data"]
        credit_balance = _decimal(balance["available_cents"], "available_cents")
        usd = _decimal(balance["available_usd"], "available_usd")
    except (KeyError, TypeError) as error:
        raise BalanceError("VidLab response did not include available balance") from error
    return ProviderCredits("vidlab", credit_balance, usd)


def _runware(key: str) -> ProviderCredits:
    payload = _request_json(
        "POST",
        "https://api.runware.ai/v1",
        {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        [
            {
                "taskType": "accountManagement",
                "taskUUID": str(uuid4()),
                "operation": "getDetails",
            }
        ],
    )
    try:
        records = payload["data"] if isinstance(payload, dict) else payload
        account = records[0]
        credit_balance = _decimal(account["balance"], "balance")
    except (IndexError, KeyError, TypeError) as error:
        raise BalanceError("Runware response did not include account balance") from error
    return ProviderCredits("runware", credit_balance, None)


def _seeapi(key: str) -> ProviderCredits:
    base_url = os.environ.get("SEEAPI_API_BASE_URL", "https://api.seeapi.com").rstrip("/")
    payload = _request_json(
        "GET",
        f"{base_url}/v1/credits",
        {"Authorization": f"Bearer {key}"},
    )
    account = payload.get("data", payload) if isinstance(payload, dict) else None
    if not isinstance(account, dict):
        raise BalanceError("SeeAPI response did not include a credit balance")
    for field in ("credits", "credit_balance", "available_credits"):
        if field in account:
            return ProviderCredits("seeapi", _decimal(account[field], field), None)
    raise BalanceError("SeeAPI response did not include a recognized credit balance field")


PROVIDER_CHECKS: tuple[tuple[str, str, Callable[[str], ProviderCredits] | None], ...] = (
    ("fal", "FAL_API_KEY", _fal),
    ("kie", "KIE_API_KEY", _kie),
    ("vidlab", "VIDLAB_API_KEY", _vidlab),
    ("byteplus", "BYTEPLUS_API_KEY", None),
    ("luma", "LUMA_API_KEY", _luma),
    ("runware", "RUNWARE_API_KEY", _runware),
    ("seeapi", "SEEAPI_API_KEY", _seeapi),
    ("higgsfield", "HIGGSFIELD_API_KEY", None),
    ("pixverse", "PIXVERSE_API_KEY", _pixverse),
)


def check_all_providers() -> tuple[list[ProviderCredits], list[str]]:
    balances: list[ProviderCredits] = []
    failures: list[str] = []
    for provider, key_name, check in PROVIDER_CHECKS:
        key = os.environ.get(key_name)
        if check is None:
            print(f"{provider}: no documented API balance endpoint", file=sys.stderr)
            balances.append(ProviderCredits(provider, None, None))
        elif not key:
            print(f"{provider}: {key_name} is not set", file=sys.stderr)
            balances.append(ProviderCredits(provider, None, None))
        else:
            try:
                balances.append(check(key))
            except (BalanceError, urllib3.exceptions.HTTPError) as error:
                print(f"{provider}: balance check failed: {error}", file=sys.stderr)
                balances.append(ProviderCredits(provider, None, None))
                failures.append(provider)
    return balances, failures


def _format_amount(value: Decimal | None, *, currency: bool = False) -> str:
    if value is None:
        return "N/A"
    return f"${value:.2f}" if currency else f"{value.normalize():f}"


def main() -> int:
    balances, failures = check_all_providers()
    print()
    print(f"{'Provider':<14} {'Credits':>14} {'USD':>12}")
    for balance in balances:
        print(
            f"{balance.provider:<14} "
            f"{_format_amount(balance.credits):>14} "
            f"{_format_amount(balance.usd, currency=True):>12}"
        )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
