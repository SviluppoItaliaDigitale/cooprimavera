#!/usr/bin/env python3
"""Aggiorna le skill per videogiochi (raccolta gamedev-skills) copiate identiche in .claude/skills/.

Legge .claude/gamedev-skills/versione.json (commit installato ed elenco delle skill), guarda l'ultimo
commit della raccolta su GitHub e, se è cambiato, la scarica, fa i controlli di sicurezza e ricopia le
skill identiche. Non unisce nulla: il workflow aggiorna-gamedev-skills.yml apre una pull request.
Identico in tutti i repository. Uscita: 0 fatto o niente da fare, 1 fonte illeggibile, 2 controllo fallito.

  python3 scripts/aggiorna-gamedev-skills.py              # aggiorna se serve
  python3 scripts/aggiorna-gamedev-skills.py --controlla  # solo verifica la copia installata
  python3 scripts/aggiorna-gamedev-skills.py --sorgente DIR --commit SHA   # prova da una cartella locale
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ORIGINE = "https://github.com/gamedev-skills/awesome-gamedev-agent-skills"
RADICE = Path(__file__).resolve().parent.parent
SKILLS = RADICE / ".claude" / "skills"
AGENTI = RADICE / ".agents" / "skills"
NOTE = RADICE / ".claude" / "gamedev-skills"
VERSIONE = NOTE / "versione.json"
INVISIBILI = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]")
VIETATI_FRONTMATTER = re.compile(r"^(allowed-tools|hooks)\s*:", re.M)


def leggi_versione():
    return json.loads(VERSIONE.read_text(encoding="utf-8"))


def ultimo_commit():
    r = subprocess.run(["git", "ls-remote", ORIGINE, "HEAD"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not r.stdout.strip():
        print(f"ERRORE: non riesco a leggere {ORIGINE}: {r.stderr.strip()}")
        sys.exit(1)
    return r.stdout.split()[0]


def skill_della_sorgente(src: Path):
    """Elenco (nome, cartella) di tutte le skill trovate, doppioni compresi: li scarta controlli()."""
    cartelle = [src / "router"] + sorted(p.parent for p in (src / "skills").rglob("SKILL.md"))
    return [(c.name, c) for c in cartelle if (c / "SKILL.md").is_file()]


def controlli(src: Path, trovate: list, installate: list):
    errori = []
    lic_file = src / "LICENSE"
    lic = lic_file.read_text(encoding="utf-8", errors="replace") if lic_file.is_file() else ""
    if "Apache License" not in lic or "Version 2.0" not in lic:
        errori.append("la licenza non è più Apache-2.0")
    # Struttura della fonte: se non è quella attesa non si tocca nulla (regola guasti, punto 2).
    if not (src / "router" / "SKILL.md").is_file() or not (src / "skills").is_dir():
        errori.append("struttura della raccolta non riconosciuta (mancano router/SKILL.md o skills/)")
    nomi = [n for n, _ in trovate]
    doppi = sorted({n for n in nomi if nomi.count(n) > 1})
    if doppi:
        errori.append("skill con lo stesso nome in cartelle diverse: " + ", ".join(doppi))
    nuove = dict(trovate)
    tolte = set(installate) - set(nuove)
    if len(nuove) < 10 or len(tolte) > max(5, len(installate) // 4):
        errori.append(f"trovate {len(nuove)} skill e ne sparirebbero {len(tolte)} su {len(installate)}: "
                      "troppe per un aggiornamento normale, la raccolta va riletta a mano")
    for nome, cartella in nuove.items():
        if (SKILLS / nome).exists() and nome not in installate:
            errori.append(f"{nome}: esiste già una nostra skill con questo nome")
        testo = (cartella / "SKILL.md").read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^name:\s*(\S+)\s*$", testo, re.M)
        if not m or m.group(1) != nome:
            errori.append(f"{nome}: il campo name non coincide con la cartella")
        fm = testo.split("---", 2)[1] if testo.startswith("---") else ""
        if VIETATI_FRONTMATTER.search(fm):
            errori.append(f"{nome}: chiede permessi (allowed-tools) o hook")
        for f in cartella.rglob("*"):
            rel = f"{nome}/{f.relative_to(cartella)}"
            if f.is_symlink():
                errori.append(f"{rel}: collegamento simbolico")
            elif f.is_file():
                if f.stat().st_size > 5_000_000:
                    errori.append(f"{rel}: file più grande di 5 MB")
                if f.suffix in {".md", ".py", ".sh", ".js", ".ts", ".gd", ".cs", ".lua", ".json", ".yml", ".yaml", ".txt"}:
                    if INVISIBILI.search(f.read_text(encoding="utf-8", errors="replace")):
                        errori.append(f"{rel}: caratteri invisibili")
                if f.name in {".env", "settings.json"} or f.suffix in {".exe", ".dll", ".so", ".dylib"}:
                    errori.append(f"{rel}: file non ammesso")
    return errori


def uguali(a: Path, b: Path):
    return subprocess.run(["diff", "-rq", str(a), str(b)], capture_output=True).returncode == 0


def controlla_installata():
    v = leggi_versione()
    if len(v["skill"]) < 10 or "router" not in v["skill"]:
        print(f"versione.json elenca {len(v['skill'])} skill senza il router: copia non valida")
        return 2
    mancanti = [n for n in v["skill"] if not (SKILLS / n / "SKILL.md").is_file()]
    rotti = [n for n in v["skill"] if AGENTI.is_dir() and not AGENTI.is_symlink() and not (AGENTI / n / "SKILL.md").exists()]
    for n in mancanti:
        print(f"manca .claude/skills/{n}")
    for n in rotti:
        print(f"manca o è rotto .agents/skills/{n}")
    print(f"{len(v['skill'])} skill, commit {v['commit'][:7]}: " + ("tutto a posto" if not (mancanti or rotti) else "da sistemare"))
    return 0 if not (mancanti or rotti) else 2


def aggiorna(src: Path, commit: str):
    v = leggi_versione()
    trovate = skill_della_sorgente(src)
    errori = controlli(src, trovate, v["skill"])
    if errori:
        print("CONTROLLI FALLITI, nessuna copia:")
        for e in errori:
            print(" -", e)
        return 2
    nuove = dict(trovate)
    vecchie = set(v["skill"])
    aggiunte = sorted(set(nuove) - vecchie)
    tolte = sorted(vecchie - set(nuove))
    cambiate = sorted(n for n in set(nuove) & vecchie if not uguali(nuove[n], SKILLS / n))
    for n in tolte:
        shutil.rmtree(SKILLS / n, ignore_errors=True)
    for n, cartella in nuove.items():
        if (SKILLS / n).exists():
            shutil.rmtree(SKILLS / n)
        shutil.copytree(cartella, SKILLS / n, symlinks=True)
    # Dove .agents/skills è una cartella vera (assistente-personale) servono i collegamenti.
    if AGENTI.is_dir() and not AGENTI.is_symlink():
        for n in tolte:
            if (AGENTI / n).is_symlink():
                (AGENTI / n).unlink()
        for n in nuove:
            if not (AGENTI / n).exists():
                os.symlink(f"../../.claude/skills/{n}", AGENTI / n)
    for nome in ("LICENSE", "NOTICE"):
        if (src / nome).is_file():
            shutil.copy2(src / nome, NOTE / nome)
    VERSIONE.write_text(json.dumps({"origine": ORIGINE, "commit": commit, "skill": sorted(nuove)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    righe = [f"Da `{v['commit'][:7]}` a `{commit[:7]}` ({ORIGINE}/compare/{v['commit'][:7]}...{commit[:7]}).",
             f"- Skill: {len(nuove)} (aggiunte {len(aggiunte)}, tolte {len(tolte)}, cambiate {len(cambiate)})."]
    for titolo, el in (("Aggiunte", aggiunte), ("Tolte", tolte), ("Cambiate", cambiate)):
        if el:
            righe.append(f"- {titolo}: " + ", ".join(f"`{n}`" for n in el))
    riassunto = "\n".join(righe)
    print(riassunto)
    uscita = os.environ.get("GITHUB_OUTPUT")
    if uscita:
        with open(uscita, "a", encoding="utf-8") as f:
            f.write(f"aggiornato=1\ncommit={commit}\ncorto={commit[:7]}\nriassunto<<FINE\n{riassunto}\nFINE\n")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--controlla", action="store_true")
    ap.add_argument("--sorgente", type=Path)
    ap.add_argument("--commit")
    a = ap.parse_args()
    if a.controlla:
        return controlla_installata()
    v = leggi_versione()
    if a.sorgente:
        return aggiorna(a.sorgente, a.commit or "prova-locale")
    commit = ultimo_commit()
    if commit == v["commit"]:
        print(f"Nessun aggiornamento: la raccolta è ancora al commit {commit[:7]}.")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(["git", "clone", "-q", "--depth", "1", ORIGINE, tmp + "/r"], capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            print(f"ERRORE: download non riuscito: {r.stderr.strip()}")
            return 1
        return aggiorna(Path(tmp) / "r", commit)


if __name__ == "__main__":
    sys.exit(main())
