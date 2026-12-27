"""Cross-check collected laps against opened VizieR tables."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIZ = ROOT / "cache" / "published_third_stars" / "vizier"
SAMPLE = ROOT / "published_third_stars.csv"


def data_rows(path: Path) -> list[list[str]]:
    rows = []
    started = False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        if not started:
            if "\t" in line and not line.startswith(" ") and "---" not in line:
                # header or units
                if any(ch.isalpha() for ch in line.split("\t")[0]):
                    continue
            if set(line.replace("\t", "").replace("-", "").replace(" ", "")) == set():
                started = True
                continue
            if line.split("\t")[0].strip()[:1].isdigit() or line.split("\t")[0].strip().startswith("KIC"):
                started = True
            else:
                continue
        if started:
            rows.append([c.strip() for c in line.split("\t")])
    return rows


def load_sample(paper_substr: str) -> dict[str, dict[str, str]]:
    with SAMPLE.open(encoding="utf-8", newline="") as fh:
        return {r["star"]: r for r in csv.DictReader(fh) if paper_substr in r["paper"]}


def main() -> None:
    # Borkovits 2016 tables 3-8: KIC, P2
    b16 = {}
    for name in [
        "retry_borkovits2016_t3.tsv",
        "retry_borkovits2016_t4.tsv",
        "retry_borkovits2016_t5.tsv",
        "retry_borkovits2016_t6.tsv",
        "retry_borkovits2016_t7.tsv",
        "retry_borkovits2016_t8.tsv",
    ]:
        path = VIZ / name
        text = path.read_text(encoding="utf-8", errors="replace")
        header = None
        for line in text.splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = [c.strip() for c in line.split("\t")]
            if header is None:
                if parts[0] == "KIC":
                    header = parts
                continue
            if parts[0] in {"d", ""} or parts[0].startswith("-"):
                continue
            if not parts[0].isdigit():
                continue
            rec = dict(zip(header, parts))
            b16[f"KIC {int(rec['KIC'])}"] = rec.get("P2", "")
    sample = load_sample("1510.08272")
    mismatch = []
    missing = []
    for star, rec in sample.items():
        if star not in b16:
            missing.append(star)
            continue
        if abs(float(rec["lap_d"]) - float(b16[star])) > 0.011:
            mismatch.append((star, rec["lap_d"], b16[star]))
    extra = [s for s in b16 if s not in sample]
    print("borkovits2016 sample", len(sample), "vizier", len(b16), "missing", len(missing), "mismatch", len(mismatch), "extra", len(extra))
    print("b16 missing", missing[:8], "mismatch", mismatch[:8], "extra", extra[:8])

    # Conroy table 4
    conroy = {}
    path = VIZ / "retry_conroy2014_t4.tsv"
    header = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        parts = [c.strip() for c in line.split("\t")]
        if header is None:
            if parts[0] == "KIC":
                header = parts
            continue
        if not parts[0][:1].isdigit():
            continue
        rec = dict(zip(header, parts))
        conroy[f"KIC {int(rec['KIC'])}"] = rec.get("P3", "")
    sample = load_sample("1306.0512")
    mismatch = []
    missing = []
    for star, rec in sample.items():
        if star not in conroy:
            missing.append(star)
            continue
        if abs(float(rec["lap_d"]) - float(conroy[star])) > 0.011:
            mismatch.append((star, rec["lap_d"], conroy[star]))
    extra = [s for s in conroy if s not in sample]
    print("conroy sample", len(sample), "vizier", len(conroy), "missing", len(missing), "mismatch", len(mismatch), "extra", len(extra))
    print("conroy missing", missing[:8], "mismatch", mismatch[:8], "extra", extra[:8])

    # Hajdu 2019 tables 1-3
    hajdu = {}
    for name in ["retry_hajdu2019_t1.tsv", "retry_hajdu2019_t2.tsv", "retry_hajdu2019_t3.tsv"]:
        header = None
        for line in (VIZ / name).read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = [c.strip() for c in line.split("\t")]
            if header is None:
                if parts[0] == "ID":
                    header = parts
                continue
            if not parts[0][:1].isdigit():
                continue
            rec = dict(zip(header, parts))
            star = f"OGLE-BLG-ECL-{int(rec['ID']):06d}"
            hajdu[star] = rec.get("P2", "")
    sample = load_sample("1903.00674")
    mismatch = []
    missing = []
    for star, rec in sample.items():
        if star not in hajdu:
            missing.append(star)
            continue
        if abs(float(rec["lap_d"]) - float(hajdu[star])) > 0.011:
            mismatch.append((star, rec["lap_d"], hajdu[star]))
    extra = [s for s in hajdu if s not in sample]
    print("hajdu2019 sample", len(sample), "vizier", len(hajdu), "missing", len(missing), "mismatch", len(mismatch), "extra", len(extra))
    print("hajdu missing", missing[:8], "mismatch", mismatch[:8], "extra", extra[:8])


if __name__ == "__main__":
    main()
