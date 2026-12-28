import json,sys,os,subprocess,shutil
d=sys.argv[1]; W="/mnt/c/Temp/gvlogo"; os.makedirs(W,exist_ok=True)
idx=json.load(open(f"{d}/svg/index.json"))
chrome="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
base=[chrome,"--headless=new","--disable-gpu","--mute-audio","--no-first-run",r"--user-data-dir=C:\Temp\gvlogo-profil","--hide-scrollbars"]
for sub in ("png","pdf"): os.makedirs(f"{d}/pakke/{sub}",exist_ok=True)
for e in idx:
    n=e["name"]; svg=open(f"{d}/svg/{n}.svg").read(); open(f"{W}/{n}.svg","w").write(svg)
    for px in (1000,3000):
        h=round(e["h"]*px/e["w"])
        open(f"{W}/p.html","w").write(f'<!doctype html><html><body style="margin:0;background:transparent"><img src="{n}.svg" width="{px}" height="{h}" style="display:block"></body></html>')
        subprocess.run(base+["--default-background-color=00000000",f"--window-size={px},{h}",fr"--screenshot=C:\Temp\gvlogo\o.png","file:///C:/Temp/gvlogo/p.html"],cwd="/mnt/c",capture_output=True,timeout=90)
        shutil.move(f"{W}/o.png",f"{d}/pakke/png/{n}-{px}px.png")
    wmm=e["w"]*0.2645; hmm=e["h"]*0.2645
    open(f"{W}/p.html","w").write(f'<!doctype html><html><head><style>@page{{size:{wmm:.2f}mm {hmm:.2f}mm;margin:0}}body{{margin:0}}</style></head><body><img src="{n}.svg" style="display:block;width:{wmm:.2f}mm;height:{hmm:.2f}mm"></body></html>')
    subprocess.run(base+["--no-pdf-header-footer",fr"--print-to-pdf=C:\Temp\gvlogo\o.pdf","file:///C:/Temp/gvlogo/p.html"],cwd="/mnt/c",capture_output=True,timeout=90)
    shutil.move(f"{W}/o.pdf",f"{d}/pakke/pdf/{n}.pdf")
print("ferdig",len(idx))
