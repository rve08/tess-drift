"""Print NSS/NLS/VSX facts from cache."""
from __future__ import annotations

import json
from pathlib import Path

CACHE = Path(__file__).resolve().parents[1] / "cache" / "seven_hidden"


def load(name: str):
    p = CACHE / "gaia" / name
    text = p.read_text(encoding="utf-8", errors="replace")
    if not text.strip().startswith("{"):
        print(name, "FAIL", text[:100])
        return None
    return json.loads(text)


def main() -> None:
    for name in [
        "dr3_nls_star.json",
        "dr4_nls_star.json",
        "dr3_acc_retry.json",
        "dr3_nss_retry.json",
        "dr4_nss_all.json",
        "dr4_acc_all.json",
    ]:
        payload = load(name)
        if not payload:
            continue
        cols = [c["name"] for c in payload.get("metadata", [])]
        print("\n", name, "cols", cols[:20], "nrows", len(payload.get("data") or []))
        keep = [
            i
            for i, c in enumerate(cols)
            if c
            in {
                "source_id",
                "nss_solution_type",
                "solution_type",
                "period",
                "eccentricity",
                "semi_amplitude_primary",
                "mean_velocity",
                "first_derivative_velocity",
                "second_derivative_velocity",
            }
        ]
        for row in payload.get("data") or []:
            print(" ", {cols[i]: row[i] for i in keep})

    print("\nVSX CONES")
    for p in sorted((CACHE / "vsx").glob("cone_*.txt")):
        t = p.read_text(encoding="utf-8", errors="replace")
        print(p.name, t[:220].replace("\n", " | "))

    print("\nASASSN ROWS")
    for p in sorted((CACHE / "pages").glob("asassn_cone_*.html")):
        t = p.read_text(encoding="utf-8", errors="replace")
        if "No Variables found" in t:
            print(p.name, "NONE")
            continue
        # crude: take table body snippet
        i = t.find("<tbody>")
        print(p.name, t[i : i + 500].replace("\n", " ")[:400] if i >= 0 else "NO TBODY")


if __name__ == "__main__":
    main()
