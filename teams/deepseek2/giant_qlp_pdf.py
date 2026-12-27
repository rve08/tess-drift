"""Download QLP data-product description and print the KSPSAP context (minimal PDF text grab)."""
import re
import zlib

import requests

url = "https://archive.stsci.edu/hlsps/qlp/hlsp_qlp_tess_ffi_all_tess_v1_data-prod-desc.pdf"
r = requests.get(url, timeout=120)
print("HTTP", r.status_code, len(r.content))
open("cache/giant/qlp_data_product_description.pdf", "wb").write(r.content)
data = r.content

texts = []
for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
    raw = m.group(1)
    try:
        s = zlib.decompress(raw)
    except Exception:
        continue
    # text show operators: collect parenthesised strings
    for tm in re.finditer(rb"\((?:[^()\\]|\\.)*\)", s):
        t = tm.group(0)[1:-1].decode("latin1", "replace")
        texts.append(t)
txt = " ".join(texts)
print("extracted chars", len(txt))
open("cache/giant/qlp_data_product_description.txt", "w", encoding="utf-8").write(txt)
for m in re.finditer("KSPSAP|KSP|SAP_FLUX|DET_FLUX", txt):
    print("...", txt[max(0, m.start() - 300):m.end() + 500][:800])
    print("---")
