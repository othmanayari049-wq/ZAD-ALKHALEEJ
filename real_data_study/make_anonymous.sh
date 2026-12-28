#!/bin/bash
# Copy of the code and results without author details, for double-blind review: ./make_anonymous.sh <output.zip>
set -euo pipefail
target=$(realpath -m "${1:?Provide an output ZIP path}")
if [[ -e "$target" || "$target" != *.zip ]]; then echo "Use a new .zip filename" >&2; exit 1; fi
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
D="$tmp/code_and_results"
mkdir -p "$D/paper"
git ls-files -z -- src data out PROTOCOL.md README.md requirements.txt run_all.sh check.py | tar --null -T - -cf - | tar -xf - -C "$D"
cp paper/main.src.tex paper/references.bib $D/paper/; cp -r paper/figures $D/paper/; rm -f $D/paper/figures/*.png
python3 - $D <<'P'
import re,sys,os,subprocess
D=sys.argv[1];p=D+'/paper/main.src.tex';t=open(p).read()
t=re.sub(r'\\ifblind(.*?)\\else.*?\\fi(?![a-z])',lambda m:m.group(1),t,flags=re.S);t=t.replace(r'\newif','%').replace('\\ifdefined\\BLIND\\blindtrue\\else\\blindfalse\\fi','');open(p,'w').write(t)
s=D+'/src/supp.py';x=open(s).read();x=re.sub(r'\\else [^\\]*\\fi\}',r'\\else [Author details removed for anonymous review]\\fi}',x);open(s,'w').write(x)
r=D+'/README.md';x=open(r).read();x=re.sub(r'\*\*\[Paper\].*?\n','',x,count=1);open(r,'w').write(x)
subprocess.run([sys.executable,D+'/src/paper.py'],check=True)
P
grep -rniE "ayari|tancio|gawas|othman|mohammed ali|zad.alk|qatar university|ma2407342" $D && { echo "NAMES LEFT"; exit 1; }
(cd "$tmp" && zip -qr "$target" code_and_results)
echo "written $target"
