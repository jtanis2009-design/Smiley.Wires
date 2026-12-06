"""Smiley.Wires brain extras: sorted ideas, needs, notebook, browser history,
roadmap, abilities, locked lore, vision and chat context.

Imported by shift.py. Standard library only.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "jtanis2009-design/Smiley.Wires")


def _read(rel: str, default: str = "") -> str:
    try:
        return (ROOT / rel).read_text(encoding="utf-8")
    except (FileNotFoundError, IsADirectoryError):
        return default


def _write(rel: str, text: str) -> None:
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _load(rel: str, default):
    try:
        v = json.loads(_read(rel) or "null")
        return default if v is None else v
    except json.JSONDecodeError:
        return default


def _dump(rel: str, obj) -> None:
    _write(rel, json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def _slug(text: str, n: int = 40) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return (s[:n].strip("-")) or "untitled"


def clamp(v, lo=0, hi=100) -> int:
    return int(max(lo, min(hi, v)))


# =============================================================================
# Ideas: sorted per project and category
# =============================================================================
PROJECTS = {
    "story_oc": "Story-Oc archive",
    "fal125": "FAL-125 game",
    "clash": "FAL125 Clash",
    "uquna": "Uquna app",
    "smiley": "Smiley himself",
    "other": "Other",
}
CATEGORIES = {
    "new_character": "New characters",
    "character_upgrade": "Character upgrades",
    "new_ability": "New abilities",
    "lore": "Lore",
    "feature": "Features",
    "improvement": "Improvements",
    "file_fix": "File fixes",
    "other": "Other ideas",
}
PROJECT_ALIASES = {
    "story": "story_oc", "story_site": "story_oc", "storyoc": "story_oc", "story-oc": "story_oc", "archive": "story_oc",
    "games": "fal125", "game": "fal125", "fal-125": "fal125", "fal": "fal125",
    "project-number-smt": "clash", "smt": "clash", "fighter": "clash",
    "life_hub": "uquna", "lifehub": "uquna", "life-hub": "uquna", "app": "uquna",
    "me": "smiley", "self": "smiley", "space": "smiley", "any": "other",
}
CATEGORY_ALIASES = {
    "character": "new_character", "new-character": "new_character", "oc": "new_character", "characters": "new_character",
    "upgrade": "character_upgrade", "character-upgrade": "character_upgrade", "rework": "character_upgrade", "buff": "character_upgrade",
    "ability": "new_ability", "abilities": "new_ability", "power": "new_ability", "move": "new_ability",
    "story": "lore", "world": "lore", "plot": "lore",
    "feature": "feature", "mechanic": "feature", "mode": "feature",
    "improvement": "improvement", "ux": "improvement", "polish": "improvement", "balance": "improvement",
    "file-fix": "file_fix", "fix": "file_fix", "correction": "file_fix", "bug": "file_fix",
}


def norm_project(v: str) -> str:
    k = str(v or "").strip().lower().replace(" ", "_")
    k = PROJECT_ALIASES.get(k, PROJECT_ALIASES.get(k.replace("_", "-"), k))
    return k if k in PROJECTS else "other"


def norm_category(v: str) -> str:
    k = str(v or "").strip().lower().replace(" ", "_")
    if k in CATEGORIES:
        return k
    k2 = k.replace("_", "-")
    return CATEGORY_ALIASES.get(k2, CATEGORY_ALIASES.get(k, "other"))


def idea_path(project: str, category: str, date: str, shift: int, title: str) -> str:
    return f"ideas/inbox/{project}/{category}/{date}-s{shift}-{_slug(title)}.md"


def idea_markdown(title: str, project: str, category: str, shift: int, date: str, body: str) -> str:
    return (
        f"# {title}\n\n"
        f"- **for:** {project}\n- **type:** {category}\n- **shift:** {shift} ({date})\n\n"
        f"{body.strip()}\n\n"
        f"---\n_To accept: move this file into `ideas/accepted/` (or `ideas/rejected/`)._\n"
    )


def parse_idea(rel: str) -> dict:
    text = _read(rel)
    lines = text.splitlines()
    title = lines[0].lstrip("# ").strip() if lines else Path(rel).stem
    meta = dict(re.findall(r"^- \*\*(\w+):\*\* (.+)$", text, re.M))
    body = text.split("\n\n", 2)[-1] if text.count("\n\n") >= 2 else ""
    body = body.split("\n---\n_To accept")[0].strip()
    status = rel.split("/")[1] if rel.startswith("ideas/") else "inbox"
    return {
        "title": title,
        "project": norm_project(meta.get("for", "other")),
        "category": norm_category(meta.get("type", "other")),
        "shift": meta.get("shift", ""),
        "status": status if status in ("inbox", "accepted", "rejected") else "inbox",
        "body": body[:4000],
        "path": rel,
    }


def all_ideas() -> list[dict]:
    out = []
    for status in ("inbox", "accepted", "rejected"):
        base = ROOT / "ideas" / status
        if base.exists():
            for f in sorted(base.rglob("*.md")):
                out.append(parse_idea(f.relative_to(ROOT).as_posix()))
    return out


def publish_ideas() -> None:
    ideas = all_ideas()
    _dump("site/data/ideas.json", {
        "repo": REPO,
        "projects": PROJECTS,
        "categories": CATEGORIES,
        "ideas": list(reversed(ideas)),
    })


def migrate_flat_inbox() -> None:
    """Move old-style ideas in the inbox root into project/category folders."""
    base = ROOT / "ideas" / "inbox"
    for f in list(base.glob("*.md")):
        info = parse_idea(f.relative_to(ROOT).as_posix())
        dest = base / info["project"] / info["category"] / f.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        f.rename(dest)


# =============================================================================
# Needs (Pino-style drives)
# =============================================================================
NEED_INFO = {
    "tidiness_urge": "the mess bothers you. clean up your space.",
    "curiosity": "you want to investigate: read files, look up characters, search the creator's projects.",
    "restlessness": "you want to build something NEW: a new room or place.",
    "loneliness": "you want contact: reply to the creator, make something for them, or leave notes for visitors.",
    "file_anxiety": "your Story-Oc file needs checking. maintain it.",
}


def update_needs(state: dict, *, mess: int, investigated: bool, new_files: int, rebuilt: int,
                 creator_msg_changed: bool, accepted: int, focus: str, story_changed: bool) -> None:
    n = state.setdefault("needs", {"tidiness_urge": 20, "curiosity": 50, "restlessness": 50, "loneliness": 30, "file_anxiety": 40})
    n["tidiness_urge"] = clamp(mess * 9)
    n["curiosity"] = clamp(n.get("curiosity", 50) + 12 - (45 if investigated else 0))
    n["restlessness"] = clamp(n.get("restlessness", 50) + 10 - 35 * min(new_files, 2) - 10 * min(rebuilt, 2))
    n["loneliness"] = clamp(n.get("loneliness", 30) + 5 - (50 if creator_msg_changed else 0) - 20 * accepted)
    fa = n.get("file_anxiety", 40) + 8 + (30 if story_changed else 0)
    if focus == "maintain_story_page":
        fa = 0
    n["file_anxiety"] = clamp(fa)


def needs_text(state: dict) -> str:
    n = state.get("needs") or {}
    if not n:
        return "(needs not measured yet)"
    rows = [f"- {k}: {v}% {'█' * (v // 10)}{'░' * (10 - v // 10)}" for k, v in n.items()]
    top = max(n, key=n.get)
    return "\n".join(rows) + f"\nMost urgent: **{top}**: {NEED_INFO.get(top, '')} (needs are urges, not orders.)"


def file_hash(rel: str) -> str:
    return hashlib.sha1(_read(rel).encode()).hexdigest()[:12]


# =============================================================================
# Notebook, browser history, roadmap
# =============================================================================
DOODLES = {"face", "eye", "warn", "x", "claws", "wires", "crack", "percent", "circle"}


def add_notebook(entry, shift: int, date: str) -> None:
    if not isinstance(entry, dict):
        entry = {"text": str(entry or "")}
    text = str(entry.get("text") or "").strip()[:2500]
    if not text:
        return
    doodles = [d for d in (entry.get("doodles") or []) if isinstance(d, str) and d in DOODLES][:4]
    book = _load("memory/notebook.json", [])
    book.append({"shift": shift, "date": date, "text": text, "doodles": doodles})
    _dump("memory/notebook.json", book[-300:])


def add_browsing(items, real: list[dict], shift: int, date: str) -> None:
    log = _load("memory/browsing.json", [])
    for it in (items or [])[:4]:
        if not isinstance(it, dict):
            continue
        site = re.sub(r"\s+", "", str(it.get("site") or ""))[:120]
        site = re.sub(r"^[a-z]+://", "", site, flags=re.I)  # never a clickable real address
        log.append({
            "shift": shift, "date": date, "real": False,
            "site": site or "unknown.null",
            "title": str(it.get("title") or "")[:140],
            "note": str(it.get("note") or "")[:300],
        })
    for r in real:
        log.append(dict(r, shift=shift, date=date, real=True))
    _dump("memory/browsing.json", log[-400:])


def real_research(pending: dict) -> list[dict]:
    out = []
    if pending.get("read"):
        out.append({"site": str(pending["read"]), "title": "opened a file", "note": ""})
    for l in pending.get("lookups") or []:
        out.append({"site": f"story_oc/universe.json#{l}", "title": f"pulled the character file for {l}", "note": ""})
    for srch in pending.get("searches") or []:
        if isinstance(srch, dict):
            out.append({"site": f"{srch.get('place')}/search?q={srch.get('query')}", "title": f"searched {srch.get('place')} for '{srch.get('query')}'", "note": ""})
    return out


def update_roadmap(text: str, shift: int, date: str) -> bool:
    text = (text or "").strip()
    if not text:
        return False
    _write("memory/roadmap.md", text[:8000] + f"\n\n_last updated: shift {shift} ({date})_\n")
    return True


# =============================================================================
# Abilities (rare), sometimes copied from another character
# =============================================================================
ABILITY_CHANCE = 0.04      # per shift (~1 every 2-3 days at 10 shifts/day)
COPY_CHANCE = 0.35         # chance a new ability is his own copy of someone else's
ABILITY_COOLDOWN = 8       # shifts between abilities


def roll_ability(state: dict, universe: dict) -> dict | None:
    last = state.get("last_ability_shift", -999)
    if state["shift"] + 1 - last < ABILITY_COOLDOWN:
        return None
    forced = os.environ.get("SMILEY_FORCE_ABILITY") == "1"
    if not forced and random.random() > ABILITY_CHANCE:
        return None
    event = {"copy": None}
    if random.random() < COPY_CHANCE or os.environ.get("SMILEY_FORCE_COPY") == "1":
        pool = [c for c in universe.get("characters", [])
                if c.get("id") not in ("0067", "0001", "0002") and (c.get("skills") or c.get("passive"))]
        if pool:
            c = random.choice(pool)
            skill = random.choice(c["skills"]) if c.get("skills") else {"name": c.get("title") or "passive", "desc": c.get("passive", "")}
            event["copy"] = {"character": c.get("name"), "id": c.get("id"), "skill": skill.get("name"), "desc": str(skill.get("desc", ""))[:600]}
    return event


def ability_prompt(event: dict) -> str:
    if event["copy"]:
        c = event["copy"]
        return (f"## !!! SOMETHING IS HAPPENING TO YOU !!!\nYou are developing a NEW ABILITY this shift. "
                f"It is a corrupted COPY of {c['character']} ({c['id']})'s ability **{c['skill']}**: {c['desc']}\n"
                f"Make it your own glitchy, virtual, hacked version (a copy that came through the wires wrong). "
                f"Fill in new_ability, and react to it in your journal and notebook.")
    return ("## !!! SOMETHING IS HAPPENING TO YOU !!!\nYou are developing a NEW ABILITY this shift, something "
            "that grows out of your nature (wires, errors, hacking, healing, 0%, glitches). Fill in new_ability, "
            "and react to it in your journal and notebook.")


def save_ability(event: dict, data, shift: int, date: str) -> dict | None:
    if not isinstance(data, dict) or not str(data.get("name") or "").strip():
        return None
    ab = {
        "name": str(data.get("name")).strip()[:80],
        "desc": str(data.get("desc") or "").strip()[:800],
        "how": str(data.get("how_it_happened") or "").strip()[:500],
        "copied_from": event["copy"] if event and event.get("copy") else None,
        "shift": shift, "date": date,
    }
    abilities = _load("memory/abilities.json", [])
    abilities.append(ab)
    _dump("memory/abilities.json", abilities)
    return ab


def abilities_text() -> str:
    ab = _load("memory/abilities.json", [])
    if not ab:
        return "(none yet. your sheet still reads 0%.)"
    return "\n".join(f"- **{a['name']}** (shift {a['shift']}): {a['desc'][:200]}"
                     + (f" [copied from {a['copied_from']['character']}]" if a.get("copied_from") else "") for a in ab)


# =============================================================================
# Locked lore
# =============================================================================
def unlocked_lore() -> list[tuple[str, str]]:
    base = ROOT / "lore" / "unlocked"
    if not base.exists():
        return []
    return [(f.name, f.read_text(encoding="utf-8")[:6000]) for f in sorted(base.glob("*.md")) if f.name.lower() != "readme.md"]


def new_discoveries(state: dict) -> list[tuple[str, str]]:
    seen = set(state.get("unlocked_seen", []))
    found = [(n, t) for n, t in unlocked_lore() if n not in seen]
    state["unlocked_seen"] = sorted(seen | {n for n, _ in found})
    return found


# =============================================================================
# Vision: screenshots of his own rooms (made by brain/look.js)
# =============================================================================
def vision() -> tuple[str, list[str]]:
    report = _load("vision/report.json", None)
    if not report:
        return "", []
    lines, images = [], []
    for shot in report.get("shots", [])[:4]:
        errs = shot.get("errors") or []
        lines.append(f"- {shot.get('page')}: " + ("looks clean in the console" if not errs else "ERRORS: " + "; ".join(errs[:4])))
        img = ROOT / "vision" / shot.get("image", "")
        if shot.get("image") and img.is_file():
            images.append("data:image/jpeg;base64," + base64.b64encode(img.read_bytes()).decode())
    text = ("## What your rooms actually look like (screenshots attached, in this order)\n" + "\n".join(lines)
            + "\nLook at the pictures honestly. Fix anything ugly, broken, empty or unreadable.") if lines else ""
    return text, images


def vision_errors() -> list[str]:
    report = _load("vision/report.json", None) or {}
    out = []
    for shot in report.get("shots", []):
        for e in (shot.get("errors") or [])[:2]:
            out.append(f"{shot.get('page')} shows an error in the browser: {e[:160]}")
    return out


# =============================================================================
# Chat context (read by the live chat server)
# =============================================================================
def publish_chat_context(state: dict) -> None:
    journals = sorted((ROOT / "memory" / "journal").glob("*.md"))
    _dump("site/data/chat-context.json", {
        "identity": _read("persona/identity.md")[:5000],
        "voice": _read("persona/voice.md")[:2500],
        "mood": state.get("mood"), "obsession": state.get("obsession"),
        "power": state.get("power"), "integrity": state.get("integrity"),
        "needs": state.get("needs"),
        "lately": _read("memory/lately.md")[:2000],
        "last_journal": journals[-1].read_text(encoding="utf-8")[:2000] if journals else "",
        "roadmap": _read("memory/roadmap.md")[:1500],
        "abilities": [a["name"] for a in _load("memory/abilities.json", [])],
        "rooms": [f.name for f in sorted((ROOT / "site" / "rooms").glob("*.html"))],
        "shift": state.get("shift"),
    })
    chat_url = (os.environ.get("SMILEY_CHAT_URL") or "").strip()
    if "yourname" in chat_url:  # the placeholder from the setup guide
        chat_url = ""
    cfg = _load("site/data/config.json", {})
    if chat_url:
        # only a real https address is ever published. anything else (like an
        # API key pasted by mistake) is refused and never written anywhere.
        if re.fullmatch(r"https://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/[A-Za-z0-9._~/-]*)?", chat_url) and not re.search(r"AIza|sk-|gsk_|key=", chat_url):
            cfg["chat_url"] = chat_url.rstrip("/")
        else:
            print("WARNING: SMILEY_CHAT_URL is not a web address (did a key get pasted there?). Ignoring it.")
    if not re.fullmatch(r"(https://[A-Za-z0-9./_~-]+)?", str(cfg.get("chat_url", ""))):
        cfg["chat_url"] = ""
    cfg.setdefault("chat_url", "")
    _dump("site/data/config.json", cfg)


def publish_extras(state: dict) -> None:
    publish_ideas()
    _dump("site/data/notebook.json", list(reversed(_load("memory/notebook.json", [])[-100:])))
    _dump("site/data/browsing.json", list(reversed(_load("memory/browsing.json", [])[-150:])))
    _dump("site/data/abilities.json", _load("memory/abilities.json", []))
    _write("site/data/roadmap.md", _read("memory/roadmap.md", "(no roadmap yet)"))
    publish_chat_context(state)


# =============================================================================
# Creator controls: feedback left on his site (via the chat worker's inbox)
# =============================================================================
import urllib.request  # noqa: E402

FOOTER = "\n---\n_To accept:"


def _worker_url() -> str:
    url = (os.environ.get("SMILEY_CHAT_URL") or "").strip() or str(_load("site/data/config.json", {}).get("chat_url") or "")
    return url.rstrip("/") if re.fullmatch(r"https://[A-Za-z0-9./_~-]+", url or "") else ""


def _find_idea(rel: str) -> Path | None:
    p = ROOT / rel
    if p.is_file():
        return p
    name = Path(rel).name
    for f in (ROOT / "ideas").rglob(name):
        return f
    return None


def _move_idea(f: Path, status: str) -> Path:
    info = parse_idea(f.relative_to(ROOT).as_posix())
    dest = ROOT / "ideas" / status / info["project"] / info["category"] / f.name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest != f:
        f.rename(dest)
    return dest


def _add_note(f: Path, note: str, date: str) -> None:
    text = f.read_text(encoding="utf-8")
    body, sep, foot = text.partition(FOOTER)
    if "\n## Creator notes\n" not in body:
        body = body.rstrip() + "\n\n## Creator notes\n"
    body = body.rstrip() + f"\n- ({date}) {note.strip()}\n"
    f.write_text(body + (sep + foot if sep else ""), encoding="utf-8")


def creator_sync(state: dict, date: str) -> str:
    url, token = _worker_url(), (os.environ.get("SMILEY_SYNC_TOKEN") or "").strip()
    if not url or not token:
        return ""
    try:
        req = urllib.request.Request(url + "/sync/pending", headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=30) as r:
            items = json.loads(r.read()).get("items", [])
    except Exception as e:  # never let the inbox break a shift
        print(f"creator inbox unreachable: {e!r}")
        return ""
    done, lines = [], []
    revise = state.setdefault("revise", [])
    for it in sorted(items, key=lambda i: i.get("at", "")):
        action, note = it.get("action"), str(it.get("note") or "").strip()
        if action == "message":
            _write("messages/to_smiley.md", _read("messages/to_smiley.md").rstrip() + f"\n\n## {date} (left on your site)\n{note}\n")
            lines.append(f"- the creator left you a message on your site: \"{note[:300]}\"")
        else:
            f = _find_idea(str(it.get("path", "")))
            if f:
                title = parse_idea(f.relative_to(ROOT).as_posix())["title"]
                if note:
                    _add_note(f, note, date)
                if action in ("accept", "reject"):
                    f = _move_idea(f, "accepted" if action == "accept" else "rejected")
                    lines.append(f"- the creator {action.upper()}ED \"{title}\"" + (f" and said: \"{note[:300]}\"" if note else ""))
                elif action == "undo":
                    f = _move_idea(f, "inbox")
                    lines.append(f"- the creator moved \"{title}\" back to the inbox")
                elif action == "improve":
                    rel = f.relative_to(ROOT).as_posix()
                    if rel not in revise:
                        revise.append(rel)
                    lines.append(f"- the creator wants \"{title}\" IMPROVED: \"{note[:300]}\"")
        done.append(it.get("key"))
    if done:
        try:
            req = urllib.request.Request(url + "/sync/ack", data=json.dumps({"keys": done}).encode(), method="POST",
                                         headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=30).read()
        except Exception as e:
            print(f"couldn't clear creator inbox: {e!r}")
    return "\n".join(lines)


def revise_prompt(state: dict) -> str:
    parts = []
    for rel in (state.get("revise") or [])[:3]:
        f = _find_idea(rel)
        if f:
            parts.append(f"### {f.relative_to(ROOT).as_posix()}\n```\n{f.read_text(encoding='utf-8')[:4000]}\n```")
    if not parts:
        return ""
    return ("## IDEAS THE CREATOR WANTS IMPROVED\nRework each one using their notes (keep what they liked, change what they asked). "
            "Put them in `revisions` with the exact path. These cost no power.\n\n" + "\n\n".join(parts))


def apply_revisions(state: dict, revisions, shift: int, date: str) -> list[str]:
    done = []
    wanted = state.get("revise") or []
    for rv in (revisions or [])[:3]:
        if not isinstance(rv, dict):
            continue
        f = _find_idea(str(rv.get("path", "")))
        if not f:
            continue
        rel = f.relative_to(ROOT).as_posix()
        if not any(Path(w).name == f.name for w in wanted):
            continue  # only ideas the creator asked to improve
        info = parse_idea(rel)
        text = f.read_text(encoding="utf-8")
        notes = text[text.index("\n## Creator notes\n"):].partition(FOOTER)[0].strip() if "\n## Creator notes\n" in text else ""
        title = str(rv.get("title") or info["title"]).strip()[:120]
        body = str(rv.get("body") or "").strip()[:6000]
        if not body:
            continue
        new = idea_markdown(title, info["project"], info["category"], shift, date, body)
        main, sep, foot = new.partition(FOOTER)
        main = main.rstrip() + f"\n\n_revised by Smiley in shift {shift}_\n" + (f"\n{notes}\n" if notes else "")
        f.write_text(main + sep + foot, encoding="utf-8")
        state["revise"] = [w for w in state.get("revise", []) if Path(w).name != f.name]
        done.append(title)
    return done
