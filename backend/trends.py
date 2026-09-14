"""Live Science Radar — computes trend scores from actual published-article activity.
Recency-weighted scoring over the topics attached to published articles."""
import re
from datetime import datetime, timezone, timedelta


def _slug(text: str) -> str:
    text = re.sub(r"[^a-z0-9\s-]", "", (text or "").lower()).strip()
    return re.sub(r"\s+", "-", text)[:80] or "topic"


def _parse_dt(a, now):
    for key in ("discovered_at", "published_at"):
        v = a.get(key)
        if v:
            try:
                d = datetime.fromisoformat(v)
                return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
            except (ValueError, TypeError):
                continue
    return now


async def recompute_trends(db):
    now = datetime.now(timezone.utc)
    recent_cut = now - timedelta(days=7)
    prev_cut = now - timedelta(days=14)

    arts = await db.articles.find(
        {"status": "published"},
        {"_id": 0, "topics": 1, "discovered_at": 1, "published_at": 1},
    ).to_list(3000)

    stats, co = {}, {}
    for a in arts:
        d = _parse_dt(a, now)
        topics = [str(t).strip() for t in (a.get("topics") or []) if str(t).strip()]
        for t in topics:
            s = stats.setdefault(t, {"total": 0, "recent": 0, "prev": 0})
            s["total"] += 1
            if d >= recent_cut:
                s["recent"] += 1
            elif d >= prev_cut:
                s["prev"] += 1
        for i, ti in enumerate(topics):
            bucket = co.setdefault(ti, {})
            for j, tj in enumerate(topics):
                if i != j:
                    bucket[tj] = bucket.get(tj, 0) + 1

    if not stats:
        return []

    scored = []
    for t, s in stats.items():
        raw = s["recent"] * 3 + s["total"]
        if s["prev"] > 0:
            growth = round((s["recent"] - s["prev"]) / s["prev"] * 100)
        else:
            growth = 100 if s["recent"] > 0 else 0
        growth = max(-100, min(500, growth))
        scored.append((t, s, raw, growth))

    max_raw = max(x[2] for x in scored) or 1
    scored.sort(key=lambda x: (x[2], x[1]["total"]), reverse=True)

    docs = []
    for rank, (t, s, raw, growth) in enumerate(scored[:15], 1):
        indicator = "up" if growth > 5 else ("down" if growth < -5 else "flat")
        related = sorted(co.get(t, {}).items(), key=lambda kv: kv[1], reverse=True)[:2]
        docs.append({
            "id": _slug(t), "slug": _slug(t), "topic": t,
            "trend_score": max(1, round(raw / max_raw * 100)),
            "article_count": s["total"], "growth": growth, "indicator": indicator,
            "related": [r[0] for r in related], "rank": rank,
            "updated_at": now.isoformat(),
        })

    await db.trends.delete_many({})
    if docs:
        await db.trends.insert_many([{**d} for d in docs])
    return docs
