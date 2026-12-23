"""Northstar Equity Desk: low-exposure US equities momentum bot.

Paper trading on predicted.gg across five NYSE sessions. Long-only
SPY/QQQ/AAPL/MSFT/NVDA, gross cap 15% of equity for MPPM(gamma=10),
every race order tagged mf1.<commit8>.<n>, flatten on drawdown stop,
profit lock, or before the deadline. Prices from Yahoo Finance daily closes
(predicted.gg serves no quotes). Env: CT_API_KEY, RACE_COMMIT8,
STATE_FILE, ONCE=1, FLATTEN=1.
"""
from __future__ import annotations
import csv, io, json, os, sys, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg").rstrip("/")
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
SYMBOLS = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]
GROSS_CAP, PER_CAP, MIN_USD = 0.15, 0.05, 500.0
DD_STOP, PROFIT_LOCK = -0.003, 0.005
RACE_END = datetime(2026, 12, 30, 22, 13, tzinfo=timezone.utc)

def http_json(url, key=None, payload=None):
    h = dict(UA)
    if key: h["Authorization"] = f"Bearer {key}"
    data = json.dumps(payload).encode() if payload is not None else None
    if data: h["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=h, method="POST" if data else "GET")
    with urlopen(req, timeout=30) as r: return json.loads(r.read().decode())

def closes(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=3mo&interval=1d"
    doc = http_json(url)
    result = (doc.get("chart", {}).get("result") or [{}])[0]
    quote = (result.get("indicators", {}).get("quote") or [{}])[0]
    return [float(x) for x in quote.get("close", []) if x]

def score(c):
    if len(c) < 25: return 0.0
    mom5, mom20 = c[-1]/c[-6]-1, c[-1]/c[-21]-1
    trend = (sum(c[-5:])/5)/(sum(c[-20:])/20)-1
    return 0.45*mom5 + 0.35*mom20 + 0.20*trend

def main():
    key = os.environ["CT_API_KEY"]; commit8 = os.environ["RACE_COMMIT8"]
    state_path = Path(os.environ.get("STATE_FILE", "state.json"))
    state = json.loads(state_path.read_text()) if state_path.exists() else {"n": 0, "start_equity": None}
    acct = http_json(f"{API}/v1/account", key)
    equity = float(acct["equity"])
    if state["start_equity"] is None: state["start_equity"] = equity
    ret = equity/state["start_equity"]-1
    positions = {p["symbol"]: float(p.get("qty", 0)) for p in http_json(f"{API}/v1/positions", key).get("items", [])}
    flatten = os.environ.get("FLATTEN") == "1" or ret <= DD_STOP or ret >= PROFIT_LOCK or \
        (RACE_END - datetime.now(timezone.utc)).total_seconds() < 1800
    prices, scores = {}, {}
    for s in SYMBOLS:
        c = closes(s); prices[s] = c[-1] if c else 0; scores[s] = score(c)
    targets = {s: 0.0 for s in SYMBOLS}
    if not flatten:
        pos = {s: max(0.0, v-0.002) for s, v in scores.items()}
        total = sum(pos.values())
        if total > 0:
            for s in SYMBOLS: targets[s] = min(PER_CAP, GROSS_CAP*pos[s]/total)*equity
    print(f"equity={equity:.2f} ret={ret:.4%} flatten={flatten} scores={ {k: round(v,4) for k,v in scores.items()} }")
    for s in SYMBOLS:
        cur = positions.get(s, 0.0)*prices[s]; delta = targets[s]-cur
        if abs(delta) < MIN_USD or prices[s] <= 0: continue
        qty = abs(delta)/prices[s]
        if delta < 0: qty = min(qty, abs(positions.get(s, 0.0)))
        if qty <= 0: continue
        state["n"] += 1
        order = {"client_order_id": f"mf1.{commit8}.{state['n']}", "symbol": s,
                 "asset_class": "stock", "side": "buy" if delta > 0 else "sell",
                 "type": "market", "qty": f"{qty:.4f}", "time_in_force": "day"}
        try:
            res = http_json(f"{API}/v1/orders", key, order)
            print(s, order["side"], order["qty"], res.get("order", {}).get("status", "accepted"))
        except Exception as e:
            print(s, "order failed:", e)
    state_path.write_text(json.dumps(state))
    return 0

if __name__ == "__main__":
    sys.exit(main())
