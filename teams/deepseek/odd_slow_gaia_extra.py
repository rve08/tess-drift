"""68-ds-a: Gaia DR4 nss_masses and astrophysical_parameters for the selected sample."""
from __future__ import annotations

import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
T = "https://gea.esac.esa.int/tap-server/tap/sync"


def q(sql, out):
    for k in range(4):
        try:
            r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                       "QUERY": sql}, timeout=300)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                out.write_text(r.text, encoding="utf-8")
                print(out.name, "OK", len(r.text), r.text.count("\n") - 1, "rows", flush=True)
                return True
            print(out.name, "HTTP", r.status_code, r.text[:200].replace("\n", " "), flush=True)
        except Exception as exc:  # noqa: BLE001
            print(out.name, "err", repr(exc)[:200], flush=True)
        time.sleep(3 + 3 * k)
    return False


def main():
    s = pd.read_csv(OUT / "sample_gaia.csv")
    ids = ",".join(str(int(x)) for x in s.source_id.dropna().unique())
    q(f"SELECT * FROM gaiadr4.nss_masses WHERE source_id IN ({ids})", OUT / "nss_masses.csv")
    time.sleep(1)
    q(f"SELECT * FROM gaiadr4.astrophysical_parameters WHERE source_id IN ({ids})",
      OUT / "astrophysical_parameters.csv")


if __name__ == "__main__":
    main()
