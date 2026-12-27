import pathlib,re
for tic in ["285339013","258837989"]:
    t=pathlib.Path(f"cache/odd_eclipses/tesseb_pages/{tic}.html").read_text(encoding="utf-8",errors="replace")
    txt=re.sub(r"<script.*?</script>|<style.*?</style>"," ",t,flags=re.S); txt=re.sub(r"<[^>]+>"," ",txt); txt=re.sub(r"\s+"," ",txt)
    print(tic,txt[:4200].encode("ascii","replace").decode()); print("-----")
