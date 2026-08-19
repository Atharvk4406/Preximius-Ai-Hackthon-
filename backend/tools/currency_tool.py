import requests
import time
from typing import Dict, Any

# Fallback exchange rates (relative to USD = 1.0)
FALLBACK_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "INR": 86.85,
    "JPY": 152.4,
    "CAD": 1.38,
    "AUD": 1.54,
    "CHF": 0.89,
    "CNY": 7.24,
    "SGD": 1.34,
    "NZD": 1.68,
    "AED": 3.67,
    "SAR": 3.75,
    "BRL": 5.65,
    "KRW": 1390.0,
    "MXN": 19.8,
    "SEK": 10.6,
    "NOK": 10.9,
    "RUB": 96.5,
    "ZAR": 18.2,
    "TRY": 34.2
}

def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """
    Converts money between different international currencies using live exchange rates or standard fallback rates.
    
    Args:
        amount (float): The amount of money to convert.
        from_currency (str): The standard 3-letter currency code (e.g. USD, EUR, INR, GBP, JPY).
        to_currency (str): The target 3-letter currency code (e.g. INR, USD, EUR, CAD).
        
    Returns:
        dict: Converted value, rate, timestamp, and human-readable summary.
    """
    if amount is None:
        return {"error": "Amount must be specified for currency conversion."}

    try:
        amt = float(amount)
    except (ValueError, TypeError):
        return {"error": f"Invalid numerical amount: '{amount}'"}

    from_c = str(from_currency).strip().upper()
    to_c = str(to_currency).strip().upper()

    # Normalization of common currency names
    name_map = {
        "DOLLAR": "USD", "DOLLARS": "USD", "US DOLLAR": "USD", "US DOLLARS": "USD",
        "RUPEE": "INR", "RUPEES": "INR", "INDIAN RUPEE": "INR", "RS": "INR",
        "EURO": "EUR", "EUROS": "EUR",
        "POUND": "GBP", "POUNDS": "GBP", "BRITISH POUND": "GBP",
        "YEN": "JPY", "JAPANESE YEN": "JPY",
        "DIRHAM": "AED", "DIRHAMS": "AED",
        "YUAN": "CNY", "CHINESE YUAN": "CNY",
        "AUSTRALIAN DOLLAR": "AUD", "CANADIAN DOLLAR": "CAD", "SWISS FRANC": "CHF"
    }
    from_c = name_map.get(from_c, from_c)
    to_c = name_map.get(to_c, to_c)

    # 1. Try real-time exchange rates via free Open Exchange Rates / Frankfurter API
    rate = None
    source = "live_api"
    try:
        url = f"https://open.er-api.com/v6/latest/{from_c}"
        res = requests.get(url, timeout=4)
        if res.status_code == 200:
            data = res.json()
            rates = data.get("rates", {})
            if to_c in rates:
                rate = float(rates[to_c])
    except Exception:
        pass

    # 2. Fallback to Frankfurter API if needed
    if rate is None:
        try:
            url_frankfurter = f"https://api.frankfurter.app/latest?from={from_c}&to={to_c}"
            res2 = requests.get(url_frankfurter, timeout=3)
            if res2.status_code == 200:
                data2 = res2.json()
                rates2 = data2.get("rates", {})
                if to_c in rates2:
                    rate = float(rates2[to_c])
        except Exception:
            pass

    # 3. Fallback to local rate table
    if rate is None:
        source = "static_fallback"
        from_usd_rate = FALLBACK_RATES.get(from_c)
        to_usd_rate = FALLBACK_RATES.get(to_c)

        if from_usd_rate is not None and to_usd_rate is not None:
            # Convert from_c -> USD -> to_c
            rate = to_usd_rate / from_usd_rate
        else:
            return {
                "error": f"Unsupported or unrecognized currency pair: '{from_c}' to '{to_c}'. Supported: USD, EUR, INR, GBP, JPY, CAD, AUD, CHF, CNY, AED, etc."
            }

    converted_amount = round(amt * rate, 2)
    formatted = f"{amt:,.2f} {from_c} = {converted_amount:,.2f} {to_c} (Exchange Rate: 1 {from_c} = {rate:.4f} {to_c})"

    return {
        "amount": amt,
        "from_currency": from_c,
        "to_currency": to_c,
        "exchange_rate": round(rate, 4),
        "converted_amount": converted_amount,
        "source": source,
        "formatted": formatted,
        "summary": formatted
    }
