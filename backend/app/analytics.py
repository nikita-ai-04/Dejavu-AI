from collections import defaultdict
def _avg(xs): return round(sum(xs) / len(xs), 1) if xs else 0
def stats(logs):
    hits = [l for l in logs if l["status"] == "hit"]; miss = [l for l in logs if l["status"] == "miss"]; ok = len(hits) + len(miss)
    return {"total": len(logs), "hits": len(hits), "misses": len(miss), "errors": len(logs) - ok, "hit_rate": round(len(hits) / ok * 100, 1) if ok else 0,
            "avg_latency_ms": _avg([l["latency_ms"] for l in logs if l["status"] != "error"]), "avg_hit_ms": _avg([l["latency_ms"] for l in hits]),
            "avg_miss_ms": _avg([l["latency_ms"] for l in miss]), "api_calls_avoided": len(hits), "cost_saved_usd": round(sum(float(l["saved_usd"] or 0) for l in hits), 6),
            "cost_spent_usd": round(sum(float(l["cost_usd"] or 0) for l in miss), 6), "recent": logs[:8]}
def timeseries(logs, bucket="day"):
    n = 10 if bucket == "day" else 13; g = defaultdict(lambda: {"hit": [], "miss": []})
    for l in logs:
        if l["status"] in ("hit", "miss"): g[l["created_at"][:n]][l["status"]].append(l)
    return [{"bucket": k, "hits": len(v["hit"]), "misses": len(v["miss"]), "requests": len(v["hit"]) + len(v["miss"]), "hit_ms": _avg([x["latency_ms"] for x in v["hit"]]),
             "miss_ms": _avg([x["latency_ms"] for x in v["miss"]]), "saved_usd": round(sum(float(x["saved_usd"] or 0) for x in v["hit"]), 6)} for k, v in sorted(g.items())]
def filter_logs(logs, q="", status="", sort="created_at", order="desc", page=1, size=20):
    r = [l for l in logs if (not q or q.lower() in l["prompt"].lower()) and (not status or l["status"] == status)]
    r.sort(key=lambda l: (l.get(sort) is None, l.get(sort) or 0), reverse=order == "desc")
    return {"total": len(r), "items": r[(page - 1) * size: page * size]}
