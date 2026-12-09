#!/usr/bin/env python3
"""ตรวจว่า class ทุกตัวที่ HTML/JS สร้างได้ มี CSS รองรับจริง (exit 1 ถ้าขาด)"""
import re, sys, json
def css_blocks(t): return [m.group(1) for m in re.finditer(r"<style[^>]*>([\s\S]*?)</style>", t)]
def classes(t):
    out=set()
    for m in re.finditer(r'class\s*=\s*"([^"]*)"', t):
        out.update(m.group(1).split())
    for m in re.finditer(r'classList\.(?:add|toggle)\(([^)]*)\)', t):
        out.update(re.findall(r'["\']([\w\-\[\]\/\.:]+)["\']', m.group(1)))
    bad=('${',"'",'+','?','"','(',')')
    return {c for c in out if c and not any(b in c for b in bad)}
def main(path):
    t=open(path,encoding='utf-8').read()
    css=' '.join(css_blocks(t)).replace('\\','')
    cls=classes(t)
    missing=sorted(c for c in cls if '.'+c not in css)
    print(json.dumps({'file':path,'classes':len(cls),'missing':missing},ensure_ascii=False))
    return 1 if missing else 0
if __name__=='__main__': sys.exit(main(sys.argv[1]))
