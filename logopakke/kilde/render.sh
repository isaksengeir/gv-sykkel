#!/bin/bash
# render.sh <dir> <html> <png> <w> <h>  (Chrome uten lyd, egen profil, kopierer til C:\Temp)
set -e; D=$1; W=/mnt/c/Temp/gvlogo; rm -rf $W; mkdir -p $W; cp -r $D/. $W/
cd /mnt/c && timeout 90 "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --mute-audio --no-first-run --user-data-dir='C:\Temp\gvlogo-profil' --hide-scrollbars --window-size=$4,$5 --screenshot='C:\Temp\gvlogo\out.png' "file:///C:/Temp/gvlogo/$2" >/dev/null 2>&1 || true
cp $W/out.png $3
