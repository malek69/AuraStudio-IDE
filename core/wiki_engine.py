import pathlib, re

def build_project_wiki(project_dir):
    root = pathlib.Path(project_dir).resolve(); wiki = root / "docs" / "wiki"; wiki.mkdir(parents=True, exist_ok=True)
    nav = "**Nawigacja:** [Strona Główna](Home.md) | [Moduły](Modules.md) | [Stałe & Rejestry](Constants.md) | [Struktura](Structure.md) | [Indeks API](API-Reference.md) | [Architektura](Architecture.md) | [Dystrybucja .HDF](Distribution-HDF.md)\n\n---\n\n"
    skip = {".git", "__pycache__", "releases", "build", "node_modules", ".venv", "archive", "demo_v1", "thea1200_usb_base"}
    cat, mods, consts, files = {}, [], [], []
    for p in sorted(root.rglob("*")):
        if any(x in skip for x in p.parts) or not p.is_file(): continue
        rel = str(p.relative_to(root)); files.append(rel)
        if p.suffix not in (".s", ".i", ".py", ".c", ".h"): continue
        lines = p.read_text(errors="ignore").splitlines()
        hdr = [l.lstrip(";#/ ").strip() for l in lines[:12] if l.strip().startswith((";", "#", "//")) and not set(l.strip()) <= {";", "#", "/", "=", "-", "*"}]
        mods.append((rel, len(lines), " — ".join(hdr[:2]) or "Moduł źródłowy projektu"))
        it = []
        for idx, l in enumerate(lines, 1):
            mc = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s+equ\s+([^\s;]+)(?:\s*;\s*(.*))?$", l, re.I)
            if mc: consts.append((rel, idx, mc.group(1), mc.group(2), (mc.group(3) or "").strip()))
            m = re.match(r"^(?:def\s+|class\s+)?([a-zA-Z_][a-zA-Z0-9_]*)\s*(?:\([^)]*\))?:\s*(?:(?:#|;)\s*(.*))?$", l)
            if m and not m.group(1).startswith("."):
                it.append((idx, m.group(1), (m.group(2) or "Procedura modułu").strip()))
        if it: cat[rel] = it
    tot = sum(len(v) for v in cat.values())
    rm = (root / "README.md").read_text(errors="ignore")[:1800] if (root / "README.md").exists() else ""
    (wiki / "Home.md").write_text(nav + f"# {root.name} — Encyklopedia Techniczna\n\n| Statystyka | Wartość |\n|---|---|\n| **Katalog projektu** | `{root}` |\n| **Pliki projektu** | **{len(files)}** |\n| **Moduły kodu** | **{len(mods)}** |\n| **Funkcje / Etykiety API** | **{tot}** |\n| **Stałe sprzętowe (`equ`)** | **{len(consts)}** |\n\n## Spis rozdziałów Wiki\n* **[Przegląd modułów kodu (`Modules.md`)](Modules.md)** — opis każdego pliku źródłowego i jego roli\n* **[Stałe i adresy sprzętowe (`Constants.md`)](Constants.md)** — definicje `equ` i rejestrów\n* **[Pełny Indeks API (`API-Reference.md`)](API-Reference.md)** — wszystkie {tot} procedur z podglądem kodu\n* **[Drzewo plików (`Structure.md`)](Structure.md)** — kompletna lista plików\n* **[Architektura Silnika (`Architecture.md`)](Architecture.md)** — tryby THEA1200 Bare-Metal AGA i potok klatki\n* **[Dystrybucja `.HDF` (`Distribution-HDF.md`)](Distribution-HDF.md)** — bootowalne obrazy FFS dla THEA1200 (PL/EN)\n\n---\n\n{rm}\n")
    (wiki / "Modules.md").write_text(nav + f"# Moduły projektu ({len(mods)})\n\n| Plik | Linie | Opis modułu |\n|---|---:|---|\n" + "".join(f"| [{r}](code://{r}:1) | {ln} | {d.replace('|','/')} |\n" for r, ln, d in mods))
    (wiki / "Constants.md").write_text(nav + f"# Stałe i rejestry (`equ`) ({len(consts)})\n\n| Plik | Linia | Stała | Wartość | Opis |\n|---|---:|---|---|---|\n" + "".join(f"| `{r}` | [{ln}](code://{r}:{ln}) | **{n}** | `{v}` | {d.replace('|','/')} |\n" for r, ln, n, v, d in consts[:400]))
    (wiki / "Structure.md").write_text(nav + f"# Struktura plików ({len(files)})\n\n" + "".join(f"- `{f}`\n" for f in files[:400]))
    api = [nav, f"# Indeks Funkcji API ({tot})\n\n"]
    for r, it in cat.items():
        api.append(f"## {r} ({len(it)})\n\n| Linia | Funkcja | Opis |\n|---:|---|---|\n" + "".join(f"| [{ln}](code://{r}:{ln}) | **{nm}** | {ds.replace('|','/')} |\n" for ln, nm, ds in it) + "\n")
    (wiki / "API-Reference.md").write_text("".join(api))
    return wiki, tot

def search_wiki(project_dir, q):
    wdir = pathlib.Path(project_dir) / "docs" / "wiki"; q = q.lower().strip(); res = []
    for md in sorted(wdir.glob("*.md")):
        for idx, line in enumerate(md.read_text(errors="ignore").splitlines(), 1):
            if q in line.lower(): res.append(f"- **[{md.name}:{idx}]({md.name})**: {line.strip()[:140]}")
    return f"# Wyniki wyszukiwania: `{q}` ({len(res)})\n\n" + ("\n".join(res[:120]) or "_Brak wyników_")
