from live_observation_v0 import observation
from gateway_balance_v1 import amount
from decimal import InvalidOperation

URL = "https://api.pgsgrove.com/v1/usage"

def grove_probe(transport):
    code, payload = transport(URL)
    data = None
    if code == 200:
        try:
            windows = []
            for meter in ("weekly", "daily"):
                used = payload[meter + "_used_percent"]
                reset = payload[meter + "_resets_at"]
                if meter == "daily" and used is None and reset is None:
                    continue
                used = amount(used)
                if not 0 <= used <= 100 or not isinstance(reset, str):
                    raise ValueError("invalid window")
                windows.append({"meter": meter, "unit": "percent_of_window", "remaining_percent": float(100-used), "resets_at": reset})
            data = {"windows": windows}
        except (KeyError, TypeError, ValueError, InvalidOperation):
            pass
    return [observation("phoenix-grove", "phoenix-grove:credential-scoped", "quota_windows", URL, code, data)]
