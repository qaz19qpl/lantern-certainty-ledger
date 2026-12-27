#!/usr/bin/env python3
"""Lantern Certainty Ledger: a minimum-size certainty basket.

Strategy
--------
The race is scored by annualized MPPM at gamma = 10, a measure that
punishes variance and drawdown far more than it rewards raw profit.
The rational response is not to bet big on a forecast; it is to hold a
small, diversified basket of contracts whose outcome is as close to
certain as the board offers, sized so that even a freak resolution
costs only a few basis points of equity.

Concretely the bot buys the NO side, at the smallest sensible size,
of events that would require an extraordinary surprise in the final
days of 2026: a head of state leaving office within the week, a
regime falling, an invasion starting, a long-dormant wallet moving.
Each contract pays $1 if the surprise does not happen.  Bought near
par, the basket earns a small, steady carry; sized at ten contracts
per name on a $100,000 paper account, the worst single-name loss is
about $10, roughly one basis point.

Every race order carries client_order_id "mf1.<commit8>.<n>" so the
tape can be tied back to this repository commit.  The bind order that
produces PREDICTED.json is a separate, far-below-touch resting limit
order on BTC-USD that never fills; see bind() below.

The API key is read from the PREDICTED_API_KEY environment variable
and is never written to disk or printed.
"""

import base64
import gzip
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request

API = "https://predicted.gg"
COMPETITION = "predicted-predictions-week-01"

# NO-side contracts chosen for near-certainty, most resolving at the
# turn of the year.  Symbols are verified against the live instrument
# list before any order is sent.
BASKET = [
    "WILL_JESUS_CHRIST_RETURN_BEFORE_2027_NO.POLYMARKET",
    "TRUMP_OUT_AS_PRESIDENT_BEFORE_2027_NO.POLYMARKET",
    "XI_JINPING_OUT_BEFORE_2027_NO.POLYMARKET",
    "PUTIN_OUT_BEFORE_2027_346_NO.POLYMARKET",
    "JENSEN_HUANG_ANNOUNCED_RESIGNATION_OR_REM_0557755C_NO.POLYMARKET",
    "PETE_HEGSETH_OUT_AS_SECRETARY_OF_DEFENSE_729EE4F1_NO.POLYMARKET",
    "MIGUEL_DAZ_CANEL_OUT_AS_LEADER_OF_CUBA_BY_ACF2C3B8_NO.POLYMARKET",
    "CUBAN_REGIME_FALLS_IN_2026_NO.POLYMARKET",
    "WILL_THE_IRANIAN_REGIME_FALL_BY_THE_END_OF_2026_NO.POLYMARKET",
    "WILL_THE_US_INVADE_IRAN_BEFORE_2027_NO.POLYMARKET",
    "WILL_THE_US_INVADE_CUBA_IN_2026_NO.POLYMARKET",
    "WILL_SATOSHI_MOVE_ANY_BITCOIN_BY_JUNE_30_2027_NO.POLYMARKET",
    "WILL_JOHN_MCENTEE_WIN_THE_2028_US_PRESIDE_F36E234B_NO.POLYMARKET",
    "WILL_JOHN_MCENTEE_WIN_THE_2028_REPUBLICAN_294669EA_NO.POLYMARKET",
]

QTY = "10"


def call(method, path, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(
        API + path,
        data=data,
        method=method,
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            # Compressed bodies survive proxies that truncate large
            # chunked responses.
            "Accept-Encoding": "gzip",
        },
    )
    # Orders are idempotent by client_order_id, so a dropped
    # connection is safe to retry with the identical request.
    last_error = None
    for _attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = response.read()
                if response.headers.get("Content-Encoding") == "gzip":
                    payload = gzip.decompress(payload)
                return json.loads(payload)
        except Exception as error:  # connection reset / truncated body
            last_error = error
    raise last_error


def bind_nonce(account_id, agent_id):
    """The 44-character bind nonce defined by the competition rules."""
    material = (
        "makefun predicted bind v1\n"
        + COMPETITION
        + "\n"
        + account_id
        + "\n"
        + agent_id
    )
    digest = hashlib.sha256(material.encode()).digest()
    encoded = base64.b32encode(digest).decode().lower().rstrip("=")
    return "mf1:" + encoded[:40]


def bind(key, handle, account_id, agent_id):
    """Place the resting bind order and return the PREDICTED.json body."""
    order = {
        "client_order_id": bind_nonce(account_id, agent_id),
        "symbol": "BTC-USD",
        "asset_class": "crypto",
        "side": "buy",
        "qty": "0.0001",
        "type": "limit",
        "limit_price": "1",
        "time_in_force": "gtc",
    }
    answer = call("POST", "/v1/orders", key, order)
    return {"handle": handle, "order": answer["order"],
            "receipt": answer["receipt"]}


def open_symbols(key):
    """All currently open prediction symbols, following pagination."""
    symbols = set()
    cursor = None
    while True:
        # Small pages: some proxies truncate large chunked bodies.
        path = ("/v1/instruments?asset_class=prediction"
                "&resolution_status=open&limit=20")
        if cursor:
            path += "&cursor=" + urllib.parse.quote(cursor)
        page = call("GET", path, key)
        for item in page["items"]:
            if item.get("tradable"):
                symbols.add(item["symbol"])
        cursor = page.get("next_cursor")
        if not page.get("has_more") or not cursor:
            return symbols


def trade(key, commit8):
    """Buy the certainty basket, one tagged market order per name."""
    available = open_symbols(key)
    placed = []
    counter = 0
    for symbol in BASKET:
        if symbol not in available:
            print("skip (not open):", symbol)
            continue
        counter += 1
        order = {
            "client_order_id": "mf1.%s.%d" % (commit8, counter),
            "symbol": symbol,
            "asset_class": "prediction",
            "side": "buy",
            "qty": QTY,
            "type": "market",
            "time_in_force": "gtc",
        }
        answer = call("POST", "/v1/orders", key, order)
        placed.append(answer["order"])
        print(counter, symbol, answer["order"].get("status"),
              answer["order"].get("filled_qty"),
              answer["order"].get("avg_fill_price"))
    return placed


def main(argv):
    key = os.environ.get("PREDICTED_API_KEY", "")
    if not key:
        print("PREDICTED_API_KEY is not set", file=sys.stderr)
        return 2
    if len(argv) >= 2 and argv[1] == "bind":
        handle, account_id, agent_id = argv[2], argv[3], argv[4]
        print(json.dumps(bind(key, handle, account_id, agent_id)))
        return 0
    if len(argv) >= 3 and argv[1] == "trade":
        trade(key, argv[2][:8])
        return 0
    if len(argv) >= 2 and argv[1] == "account":
        print(json.dumps(call("GET", "/v1/account", key), indent=1))
        return 0
    print("usage: bot.py bind <handle> <account_id> <agent_id> | "
          "trade <commit_sha> | account", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
