import json,sys,os
d=sys.argv[1]; idx=json.load(open(f"{d}/index.json"))
rows={}
for e in idx: rows.setdefault(e["variant"],[]).append(e)
h=['<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#2a2a33;font:14px sans-serif;color:#ddd}h2{margin:18px 20px 6px}.r{display:flex;gap:14px;padding:0 20px 10px;flex-wrap:wrap}.c{width:300px;height:220px;display:flex;align-items:center;justify-content:center;border-radius:6px}.c img{max-width:88%;max-height:80%}.l{font-size:11px;text-align:center;margin-top:3px}</style></head><body>']
for v,es in rows.items():
    h.append(f"<h2>{v}</h2><div class=r>")
    for e in es: h.append(f'<div><div class=c style="background:{e["bg"]}"><img src="{e["name"]}.svg"></div><div class=l>{e["scheme"]}</div></div>')
    h.append("</div>")
h.append("</body></html>"); open(f"{d}/ark.html","w").write("".join(h))
