"""Order-book data straight from Deribit's public API, for scripts/orderbook.py.

  record <folder> <minutes>   live best quotes and trades over a websocket
  trades <folder> <YYYY-MM-DD>  one past day of trades
Files use the same columns as the tardis.dev samples.
"""
import asyncio
import csv
import gzip
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

NAME = "BTC-PERPETUAL"
QUOTE = ["timestamp", "ask_amount", "ask_price", "bid_price", "bid_amount"]
TRADE = ["timestamp", "side", "price", "amount"]


def write(root, kind, day, columns, rows):
    p = Path(root) / f"deribit_{kind}_{day}_{NAME}.csv.gz"
    with gzip.open(p, "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows(rows)
    print(f"{p.name}: {len(rows)} rows")


def trades(root, day):
    a = int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp() * 1000)
    b, seen = a + 86400000, {}
    while True:
        q = urllib.parse.urlencode({"instrument_name": NAME, "start_timestamp": a, "end_timestamp": b - 1, "count": 1000, "sorting": "asc", "include_old": "true"})
        with urllib.request.urlopen(f"https://history.deribit.com/api/v2/public/get_last_trades_by_instrument_and_time?{q}", timeout=30) as r:
            res = json.load(r)["result"]
        fresh = [t for t in res["trades"] if t["trade_id"] not in seen]
        for t in fresh:
            seen[t["trade_id"]] = (t["trade_seq"], t["timestamp"] * 1000, t["direction"], t["price"], t["amount"])
        if not res["has_more"] or not fresh:
            break
        a = res["trades"][-1]["timestamp"]
        time.sleep(0.1)
    write(root, "trades", day, TRADE, [x[1:] for x in sorted(seen.values())])


async def record(root, minutes):
    import websockets
    end, quotes, deals, breaks = time.time() + minutes * 60, [], {}, 0
    while time.time() < end:
        try:
            async with websockets.connect("wss://www.deribit.com/ws/api/v2", open_timeout=20) as ws:
                await ws.send(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "public/subscribe", "params": {"channels": [f"quote.{NAME}", f"trades.{NAME}.100ms"]}}))
                while time.time() < end:
                    m = json.loads(await asyncio.wait_for(ws.recv(), 30))
                    if m.get("error"):
                        raise SystemExit(m["error"])
                    p = m.get("params")
                    if not p:
                        continue
                    if p["channel"].startswith("quote"):
                        d = p["data"]
                        quotes.append((d["timestamp"] * 1000, d["best_ask_amount"], d["best_ask_price"], d["best_bid_price"], d["best_bid_amount"]))
                    else:
                        for t in p["data"]:
                            deals[t["trade_id"]] = (t["trade_seq"], t["timestamp"] * 1000, t["direction"], t["price"], t["amount"])
        except (OSError, asyncio.TimeoutError, websockets.WebSocketException) as e:
            breaks += 1
            print("reconnecting:", repr(e)[:200], flush=True)
            if breaks > 20:
                break
            await asyncio.sleep(2)
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    write(root, "quotes", day, QUOTE, quotes)
    write(root, "trades", day, TRADE, [x[1:] for x in sorted(deals.values())])


if __name__ == "__main__":
    cmd, root, arg = sys.argv[1:4]
    trades(root, arg) if cmd == "trades" else asyncio.run(record(root, float(arg)))
