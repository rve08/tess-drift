"""Compare published third-star laps with Gaia DR4 outer periods."""
from __future__ import annotations

import csv
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "published_third_stars.csv"
MATCH = ROOT / "cache" / "published_third_stars" / "gaia_matches.csv"
OUT_CSV = ROOT / "published_third_stars.csv"
OUT_JSON = ROOT / "cache" / "published_third_stars" / "compare_summary.json"
SEED = 20261226
N_SHUFFLE = 1000


def fnum(text: str) -> float | None:
    if text is None:
        return None
    text = str(text).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def near_ratio(a: float, b: float, frac: float = 0.05) -> bool:
    if a <= 0 or b <= 0:
        return False
    return abs(a - b) / b <= frac or abs(a - b) / a <= frac


def inner_like(period: float, inner: float | None) -> bool:
    if inner is None or inner <= 0:
        return False
    return (
        near_ratio(period, inner)
        or near_ratio(period, 0.5 * inner)
        or near_ratio(period, 2.0 * inner)
    )


def is_outer(period: float, inner: float | None) -> bool:
    if period <= 10.0:
        return False
    if inner is not None and inner > 0 and period <= 3.0 * inner:
        return False
    return True


def same_lap(p_pub: float, e_pub: float | None, p_g: float, e_g: float | None) -> tuple[bool, str]:
    if e_pub is not None and e_g is not None:
        return abs(p_pub - p_g) <= 3.0 * math.sqrt(e_pub * e_pub + e_g * e_g), ""
    return near_ratio(p_pub, p_g), "NO_PUB_ERROR" if e_pub is None else "NO_GAIA_ERROR"


def is_multiple(p_pub: float, e_pub: float | None, p_g: float, e_g: float | None) -> bool:
    for n in (2, 3, 4, 5):
        ok1, _ = same_lap(p_g, e_g, n * p_pub, None if e_pub is None else n * e_pub)
        ok2, _ = same_lap(p_pub, e_pub, n * p_g, None if e_g is None else n * e_g)
        if e_pub is None or e_g is None:
            if near_ratio(p_g, n * p_pub) or near_ratio(p_pub, n * p_g):
                return True
        elif ok1 or ok2:
            return True
    return False


def classify(p_pub: float, e_pub: float | None, p_g: float, e_g: float | None) -> tuple[str, str]:
    same, flag = same_lap(p_pub, e_pub, p_g, e_g)
    if same:
        return "SAME", flag
    if is_multiple(p_pub, e_pub, p_g, e_g):
        return "MULTIPLE", flag
    return "OTHER", flag


def nss_periods(blob: str) -> list[dict]:
    if not blob:
        return []
    try:
        rows = json.loads(blob)
    except json.JSONDecodeError:
        return []
    out = []
    for row in rows:
        period = fnum(row.get("period"))
        if period is None:
            continue
        out.append(
            {
                "period": period,
                "error": fnum(row.get("period_error")),
                "solution": str(row.get("solution_type") or ""),
            }
        )
    return out


def pick_outer(rows: list[dict], inner: float | None) -> dict | None:
    outers = [r for r in rows if is_outer(r["period"], inner)]
    if not outers:
        return None
    outers.sort(key=lambda r: r["period"], reverse=True)
    return outers[0]


def span_bin(n_laps: float | None) -> str:
    if n_laps is None:
        return "UNKNOWN SPAN"
    if n_laps < 1:
        return "under 1 lap"
    if n_laps <= 2:
        return "1 to 2 laps"
    return "more than 2 laps"


def main() -> None:
    with SAMPLE.open(encoding="utf-8", newline="") as fh:
        sample = list(csv.DictReader(fh))
    with MATCH.open(encoding="utf-8", newline="") as fh:
        matches = {r["star"]: r for r in csv.DictReader(fh)}

    out_rows = []
    for rec in sample:
        row = dict(rec)
        lap = fnum(rec.get("lap_d"))
        inner = fnum(rec.get("inner_period_d"))
        e_pub = fnum(rec.get("lap_err_d"))
        n_laps = fnum(rec.get("n_laps"))
        match = matches.get(rec["star"], {})
        row["gaia_dr4"] = match.get("gaia_dr4", "")
        row["sep_arcsec"] = match.get("sep_arcsec", "")
        row["g_mag"] = match.get("g_mag", "")
        row["gaia_outer_d"] = ""
        row["gaia_outer_err_d"] = ""
        row["gaia_solution"] = ""
        row["dr3_outer_d"] = ""
        notes = []
        if match.get("match_note"):
            notes.append(match["match_note"])
        if lap is None:
            row["compare"] = "FAILED"
            notes.append("no published lap")
            row["note"] = "; ".join(notes + [rec.get("note", "")]).strip("; ")
            out_rows.append(row)
            continue
        if lap >= 3000:
            row["compare"] = "LAP_GE_3000"
            notes.append("published lap is not under 3000 d")
            row["note"] = "; ".join(notes + [rec.get("note", "")]).strip("; ")
            out_rows.append(row)
            continue
        if match.get("fail"):
            row["compare"] = "FAILED"
            notes.append(match["fail"])
            row["note"] = "; ".join(notes + [rec.get("note", "")]).strip("; ")
            out_rows.append(row)
            continue
        if not match.get("gaia_dr4"):
            row["compare"] = "FAILED"
            notes.append("no Gaia DR4 match")
            row["note"] = "; ".join(notes + [rec.get("note", "")]).strip("; ")
            out_rows.append(row)
            continue
        nss4 = nss_periods(match.get("nss4", ""))
        nss3 = nss_periods(match.get("nss3", ""))
        if nss4 and all(inner_like(r["period"], inner) for r in nss4):
            row["compare"] = "INNER ONLY"
            row["gaia_solution"] = ",".join(sorted({r["solution"] for r in nss4}))
            notes.append("Gaia DR4 NSS periods match the close pair")
            row["note"] = "; ".join(notes + [rec.get("note", "")]).strip("; ")
            out_rows.append(row)
            continue
        outer = pick_outer(nss4, inner)
        dr3_outer = pick_outer(nss3, inner)
        if dr3_outer:
            row["dr3_outer_d"] = f"{dr3_outer['period']:.6g}"
        if outer is None:
            row["compare"] = "NO GAIA OUTER"
            if nss4:
                notes.append(
                    "DR4 NSS periods "
                    + ",".join(f"{r['period']:.6g}" for r in nss4)
                    + " are not an outer lap"
                )
            else:
                notes.append("no DR4 nss_two_body_orbit row")
            row["note"] = "; ".join(notes + [rec.get("note", "")]).strip("; ")
            out_rows.append(row)
            continue
        row["gaia_outer_d"] = f"{outer['period']:.6g}"
        row["gaia_outer_err_d"] = "" if outer["error"] is None else f"{outer['error']:.6g}"
        row["gaia_solution"] = outer["solution"]
        label, flag = classify(lap, e_pub, outer["period"], outer["error"])
        row["compare"] = label
        if flag:
            notes.append(flag)
        if label in {"SAME", "MULTIPLE"} and dr3_outer is None:
            if not match.get("dr3_id"):
                notes.append("DR3 source unmatched")
            notes.append("FIRST_TIME")
        row["span_bin"] = span_bin(n_laps)
        row["note"] = "; ".join([n for n in notes if n] + [rec.get("note", "")]).strip("; ")
        out_rows.append(row)

    fields = [
        "paper",
        "star",
        "lap_d",
        "lap_err_d",
        "stretch",
        "swing",
        "inner_period_d",
        "baseline_d",
        "n_laps",
        "gaia_dr4",
        "sep_arcsec",
        "g_mag",
        "gaia_outer_d",
        "gaia_outer_err_d",
        "gaia_solution",
        "dr3_outer_d",
        "compare",
        "note",
    ]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(out_rows)

    kept = [r for r in out_rows if r.get("gaia_outer_d") and r["compare"] in {"SAME", "MULTIPLE", "OTHER"}]
    real_agree = sum(1 for r in kept if r["compare"] in {"SAME", "MULTIPLE"})
    rng = random.Random(SEED)
    shuffle_counts = []
    laps = [(fnum(r["lap_d"]), fnum(r["lap_err_d"])) for r in kept]
    gaia = [(fnum(r["gaia_outer_d"]), fnum(r["gaia_outer_err_d"])) for r in kept]
    for _ in range(N_SHUFFLE):
        order = list(range(len(kept)))
        rng.shuffle(order)
        agree = 0
        for i, j in enumerate(order):
            p_pub, e_pub = laps[j]
            p_g, e_g = gaia[i]
            label, _flag = classify(p_pub, e_pub, p_g, e_g)
            if label in {"SAME", "MULTIPLE"}:
                agree += 1
        shuffle_counts.append(agree)

    def count(label: str) -> int:
        return sum(1 for r in out_rows if r["compare"] == label)

    by_span = defaultdict(Counter)
    for r in out_rows:
        if r["compare"] in {"SAME", "MULTIPLE", "OTHER", "INNER ONLY", "NO GAIA OUTER"}:
            by_span[span_bin(fnum(r.get("n_laps")))][r["compare"]] += 1

    first_time = [
        r
        for r in out_rows
        if r["compare"] in {"SAME", "MULTIPLE"} and "FIRST_TIME" in (r.get("note") or "")
    ]
    other = [r for r in out_rows if r["compare"] == "OTHER"]
    inner_short = [
        r
        for r in out_rows
        if r["compare"] == "INNER ONLY" and (fnum(r.get("lap_d")) or 0) < 1000
    ]
    same_short = [
        r
        for r in out_rows
        if r["compare"] == "SAME" and (fnum(r.get("n_laps")) is not None and fnum(r.get("n_laps")) < 1)
    ]
    surprises = []
    for group in (other, inner_short, same_short):
        for r in group:
            if r["star"] not in {s["star"] for s in surprises}:
                surprises.append(r)
            if len(surprises) >= 10:
                break
        if len(surprises) >= 10:
            break

    summary = {
        "n_rows": len(out_rows),
        "n_under_3000": sum(1 for r in out_rows if r["compare"] != "LAP_GE_3000"),
        "counts": dict(Counter(r["compare"] for r in out_rows)),
        "kept_with_outer": len(kept),
        "real_agree": real_agree,
        "shuffle_seed": SEED,
        "shuffle_n": N_SHUFFLE,
        "shuffle_min": min(shuffle_counts) if shuffle_counts else None,
        "shuffle_max": max(shuffle_counts) if shuffle_counts else None,
        "shuffle_mean": (sum(shuffle_counts) / len(shuffle_counts)) if shuffle_counts else None,
        "shuffle_ge_real": sum(1 for c in shuffle_counts if c >= real_agree),
        "first_time": len(first_time),
        "by_span": {k: dict(v) for k, v in by_span.items()},
        "surprises": [
            {
                "star": r["star"],
                "paper": r["paper"],
                "compare": r["compare"],
                "lap_d": r["lap_d"],
                "gaia_outer_d": r.get("gaia_outer_d", ""),
                "n_laps": r.get("n_laps", ""),
            }
            for r in surprises
        ],
        "other_stars": [r["star"] for r in other],
        "first_time_stars": [r["star"] + " | " + r["paper"] for r in first_time],
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in summary if k not in {"other_stars", "first_time_stars"}}, indent=2))


if __name__ == "__main__":
    main()
