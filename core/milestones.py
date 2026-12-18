import os, re
DOCS = ("ROADMAP.md", "README.md", "CHANGELOG.md")
RX = re.compile(r"^(\s*[-*]\s*\[)([ xX])(\]\s+)(.+)$")

def find_doc(pdir):
    if not pdir or not os.path.isdir(pdir): return None
    for n in DOCS:
        fp = os.path.join(pdir, n)
        if os.path.isfile(fp) and any(RX.match(l) for l in open(fp, encoding="utf-8", errors="ignore")):
            return fp
    for n in DOCS:
        fp = os.path.join(pdir, n)
        if os.path.isfile(fp): return fp
    return None

def load_ms(pdir):
    fp = find_doc(pdir)
    if not fp: return None, []
    out = [{"line": i, "done": m.group(2).lower() == "x", "text": m.group(4).strip()}
           for i, l in enumerate(open(fp, encoding="utf-8", errors="ignore")) if (m := RX.match(l.rstrip("\r\n")))]
    return fp, out

def toggle_ms(fp, idx, done):
    if not fp or not os.path.isfile(fp): return
    ls = open(fp, encoding="utf-8", errors="ignore").readlines()
    if 0 <= idx < len(ls) and (m := RX.match(ls[idx].rstrip("\r\n"))):
        ls[idx] = f"{m.group(1)}{'x' if done else ' '}{m.group(3)}{m.group(4)}\n"
        open(fp, "w", encoding="utf-8").writelines(ls)

def add_ms(pdir, txt):
    fp = find_doc(pdir) or os.path.join(pdir, "ROADMAP.md")
    cur = open(fp, encoding="utf-8", errors="ignore").read() if os.path.isfile(fp) else ""
    with open(fp, "a", encoding="utf-8") as f:
        if not cur.strip(): f.write("# Roadmap & Kamienie Milowe\n\n")
        if cur and not cur.endswith("\n"): f.write("\n")
        f.write(f"- [ ] {txt}\n")
