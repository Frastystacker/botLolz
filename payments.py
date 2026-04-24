"""
payments.py — Интеграция с CryptoBot API (pay.crypt.bot)
=========================================================
Документация: https://help.crypt.bot/crypto-pay-api
Получить токен: @CryptoBot → «Create App»
"""

import aiohttp
import logging

log = logging.getLogger("payments")

CRYPTOBOT_API = "https://pay.crypt.bot/api"

# ─── Поддерживаемые валюты ────────────────────────────────────────────────────

CURRENCIES = {
    "USDT": {"label": "💵 USDT",  "emoji": "💵"},
    "TON":  {"label": "💎 TON",   "emoji": "💎"},
}

# ─── Тарифы Pro ───────────────────────────────────────────────────────────────

PLANS = {
    "pro_30": {
        "label":       "⭐ Pro — 30 дней",
        "days":        30,
        "amount_usd":  4.50,
        "description": "LolzLoader PRO на 30 дней",
    },
    "pro_14": {
        "label":       "🔥 Pro — 14 дней",
        "days":        14,
        "amount_usd":  2.50,
        "description": "LolzLoader PRO на 14 дней",
    },
    "pro_forever": {
        "label":       "👑 Pro — Навсегда",
        "days":        0,
        "amount_usd":  10.00,
        "description": "LolzLoader PRO навсегда",
    },
}

# ─── Примерные курсы (фолбэк если API недоступен) ────────────────────────────
# CryptoBot сам пересчитывает fiat → crypto, поэтому для USDT/TON
# мы используем currency_type=crypto и передаём сумму напрямую.
# USDT ≈ 1:1 к USD, TON — пересчитываем через fiat.

async def get_ton_rate() -> float:
    """Получает текущий курс TON/USD через CoinGecko (публичный, без ключа)."""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={"ids": "the-open-network", "vs_currencies": "usd"},
                timeout=aiohttp.ClientTimeout(total=5),
            ) as resp:
                data = await resp.json()
                return float(data["the-open-network"]["usd"])
    except Exception as e:
        log.warning(f"TON rate fetch failed, using fallback: {e}")
        return 6.0   # фолбэк ~$6 за TON


async def create_invoice(
    api_token: str,
    plan_key: str,
    user_id: int,
    currency: str = "USDT",
) -> dict | None:
    """
    Создаёт счёт в CryptoBot в выбранной валюте (USDT / TON).
    Возвращает словарь с данными инвойса или None при ошибке.
    """
    plan = PLANS.get(plan_key)
    if not plan:
        log.error(f"Unknown plan: {plan_key}")
        return None
    if currency not in CURRENCIES:
        log.error(f"Unknown currency: {currency}")
        return None

    usd_amount = plan["amount_usd"]

    if currency == "USDT":
        # USDT ≈ USD 1:1 — передаём через fiat для точности
        payload = {
            "currency_type":   "fiat",
            "fiat":            "USD",
            "accepted_assets": "USDT",
            "amount":          f"{usd_amount:.2f}",
            "description":     f"{plan['description']} | USDT (user {user_id})",
            "payload":         f"{plan_key}:{user_id}:{currency}",
            "paid_btn_name":   "callback",
            "paid_btn_url":    "https://t.me/LolzLoaderBot",
            "expires_in":      3600,
        }
    else:  # TON
        ton_rate = await get_ton_rate()
        ton_amount = round(usd_amount / ton_rate, 4)
        payload = {
            "currency_type": "crypto",
            "currency":      "TON",
            "amount":        str(ton_amount),
            "description":   f"{plan['description']} | TON ≈ ${usd_amount:.2f} (user {user_id})",
            "payload":       f"{plan_key}:{user_id}:{currency}",
            "paid_btn_name": "callback",
            "paid_btn_url":  "https://t.me/LolzLoaderBot",
            "expires_in":    3600,
        }

    headers = {
        "Crypto-Pay-API-Token": api_token,
        "Content-Type":         "application/json",
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{CRYPTOBOT_API}/createInvoice",
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                data = await resp.json()
                if data.get("ok"):
                    inv = data["result"]
                    log.info(
                        f"Invoice created: #{inv['invoice_id']} "
                        f"plan={plan_key} currency={currency} user={user_id}"
                    )
                    # Добавляем удобные поля для отображения
                    inv["_currency"]   = currency
                    inv["_usd_amount"] = f"{usd_amount:.2f}"
                    if currency == "TON":
                        inv["_crypto_amount"] = str(ton_amount)
                    return inv
                else:
                    log.error(f"CryptoBot error: {data}")
                    return None
    except Exception as e:
        log.error(f"CryptoBot request failed: {e}")
        return None


async def check_invoice(api_token: str, invoice_id: int) -> dict | None:
    """Проверяет статус счёта."""
    headers = {"Crypto-Pay-API-Token": api_token}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{CRYPTOBOT_API}/getInvoices",
                params={"invoice_ids": invoice_id},
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                data = await resp.json()
                if data.get("ok") and data["result"]["items"]:
                    return data["result"]["items"][0]
    except Exception as e:
        log.error(f"Check invoice failed: {e}")
    return None

