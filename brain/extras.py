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
    "gear": "Gear & blueprints",
    "containment": "Containment plans",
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
    "cyberware": "gear", "weapon": "gear", "trap": "gear", "item": "gear", "equipment": "gear", "blueprint": "gear",
    "containment-plan": "containment", "containment_plan": "containment", "protocol": "containment",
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
    "tidiness_urge": "the mess bothers you. it physically hurts. sweep and patch it away NOW (cheap), then get back to work.",
    "curiosity": "you want to investigate: study a character file, read your creator's projects, research something.",
    "restlessness": "you want to make something NEW: a room, an artwork, a toy, a story.",
    "crowding": "your space is getting crowded. merge, demolish or retire weak rooms and artworks.",
    "craft_pride": "your rooms aren't good enough. redo your weakest room properly.",
}
OLD_NEEDS = ("loneliness", "file_anxiety")


def update_needs(state: dict, *, mess: int, investigated: bool, new_files: int, rebuilt: int,
                 creator_msg_changed: bool, accepted: int, focus: str, story_changed: bool) -> None:
    n = state.setdefault("needs", {"tidiness_urge": 20, "curiosity": 50, "restlessness": 50})
    for k in OLD_NEEDS:
        n.pop(k, None)
    n["tidiness_urge"] = clamp(mess * 9)
    n["curiosity"] = clamp(n.get("curiosity", 50) + 12 - (45 if investigated else 0))
    n["restlessness"] = clamp(n.get("restlessness", 50) + 10 - 35 * min(new_files, 2) - 10 * min(rebuilt, 2))
    n["crowding"] = crowding_level()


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
        item = dict(r, shift=shift, date=date, real=True)
        if item.get("url") and not str(item["url"]).startswith(("https://", "http://")):
            item.pop("url", None)
        log.append(item)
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
ABILITY_CHANCE = 0.065     # per shift (~1 every 2-3 days at 6 shifts/day)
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


# =============================================================================
# Big builds, art-director critic, craft pride, ambition
# =============================================================================
BIG_EVERY = 2                     # every 2nd shift is a big build (6 shifts a day -> 3 big jobs a day)
BIG_MODEL = "gemini-3.5-flash"    # stronger model for big builds (override: SMILEY_BIG_MODEL)


def is_big_build(state: dict) -> bool:
    if os.environ.get("SMILEY_FORCE_BIG") == "1":
        return True
    amb = state.get("ambition") or {}
    return (state["shift"] + 1) % BIG_EVERY == 0 or bool(amb.get("big_next"))


def big_build_kind(state: dict) -> str:
    """Big builds alternate between a big ROOM and a big ARTWORK."""
    forced = (os.environ.get("SMILEY_BIG_KIND") or "").strip().lower()
    if forced in ("room", "art"):
        return forced
    return "art" if ((state["shift"] + 1) // BIG_EVERY) % 2 else "room"


def big_build_prompt(state: dict) -> str:
    amb = state.get("ambition") or {}
    step = next((s["text"] for s in amb.get("steps", []) if not s.get("done")), None)
    if big_build_kind(state) == "art":
        return (
            "## !!! BIG ART SHIFT !!!\n"
            "This shift you make ONE real artwork: a finished illustration, not a symbol in a box. "
            "Use your artist's vision (see art direction): scenes, subjects, freehand pen, canvas, or hand-written SVG.\n"
            "- pick a subject and a moment that you have NOT drawn before (check your creative history). "
            "It doesn't have to be the facility: landscapes, creatures, portraits of other characters, a comic strip, "
            "a poster, a still life, a dream, a map, pixel art...\n"
            "- compose it in depth: background, middle ground, foreground subject, small hidden details\n"
            "- a light source and shadow (glow + hatching), in YOUR palette: red, white and black (paper + ink + red, or void + white + red light). No other colours except one tiny accent with a reason\n"
            "- 15-40+ drawn elements, many drawn freehand by you, at least 700px wide\n"
            "- give it a title, a short caption in your voice, and a line in your creative log\n"
            "- optional: make it alive (boil, a hover detail, a hidden thing to click, a day/night toggle)\n"
            "- put it on its own page: site/rooms/art-<name>.html (art kit, a door back, a <title> and a "
            "<meta name=\"description\"> caption). It is hung in /gallery.html automatically; you may also link it from a room where it belongs\n"
            "- after you build it, you will SEE a screenshot and the art director's notes, and get one pass to fix it\n"
            + (f"If your ambition's next step is art, this can be it: \"{step}\".\n" if step else "")
            + "Ideas and notebook can be short this shift. Builds: the artwork page (plus a link from a room if it fits)."
        )
    return (
        "## !!! BIG BUILD SHIFT !!!\n"
        "This shift you put EVERYTHING into ONE room (new, or a full rebuild of a weak one). This is your craft. "
        "Make it the best thing in your space:\n"
        "- a clear concept and atmosphere (a place with a story, not a page with a title)\n"
        "- at least 3 interactive parts (terminal with many commands, doors, hidden secrets, files, keypad, eye, lights, sounds)\n"
        "- real illustrations, not lone kit symbols: at least one composed scene (data-scene or your freehand pen) that shows the place\n"
        "- lots of writing in your voice, secrets that reward exploring\n"
        "- links to and from neighbouring rooms, maybe a code that opens something elsewhere\n"
        "- 15-100KB of hand-made HTML/CSS/JS is normal for a big build; it can be a folder (index.html + style.css + script.js)\n"
        "- after you build it, you will SEE screenshots and the art director's notes, and get one pass to fix it\n"
        + (f"Good candidate: your ambition's next step: \"{step}\".\n" if step else "")
        + "Ideas and notebook can be short this shift. Builds: 1 room (plus small fixes elsewhere if needed)."
    )


CRITIC_SYSTEM = """You are the art director of a creepy, glitchy, hand-drawn website made by an AI character called Smiley.Wires
(black ink scribbles on paper with red error marks; or black void with red and white). You review screenshots of his rooms
honestly and specifically, like a demanding but encouraging teacher. Score 1-10:
1-3 broken/empty/unreadable, 4-5 basic (title + text + a drawing), 6-7 good (atmosphere, layout, some interaction visible),
8-9 impressive (strong concept, rich composition, clearly explorable), 10 masterpiece.
Judge the ART like an illustration teacher: a single stock symbol (circle, wires, warning sign, eye) alone in a box is NOT
an artwork and caps the page at 4. Reward real pictures: a subject, depth (background/middle/foreground), light and shadow,
his red/white/black palette used well (other colours beyond a tiny accent are off-style: say so), many hand-drawn elements, details worth discovering. In "fix", name what to draw, not just CSS tweaks.
Reply with ONE JSON object: {"rooms": [{"page": "...", "score": 1-10, "good": "what works (short)", "fix": "the most important improvements (specific)"}]}"""


def critic_review(call, pages: list[str], images: list[str], state: dict) -> str:
    """Ask the art director to score the screenshots. `call` is shift.call_model."""
    if not images or not pages:
        return ""
    if os.environ.get("SMILEY_DRY_RUN") == "1":
        verdict = {"rooms": [{"page": p, "score": 4, "good": "nice red wires", "fix": "add interaction, the page is mostly empty"} for p in pages]}
    else:
        try:
            verdict = call(CRITIC_SYSTEM, "Pages in order: " + ", ".join(pages) + "\nReview each screenshot.", images, critic=True)
        except SystemExit:
            return ""
        except Exception:
            return ""
    scores = _load("memory/room_scores.json", {})
    lines = []
    for r in (verdict.get("rooms") or [])[:6]:
        if not isinstance(r, dict) or not r.get("page"):
            continue
        try:
            sc = max(1, min(10, int(r.get("score", 5))))
        except (TypeError, ValueError):
            sc = 5
        page = str(r["page"]).replace("site/", "")
        scores[page] = {"score": sc, "good": str(r.get("good", ""))[:300], "fix": str(r.get("fix", ""))[:400], "shift": state["shift"] + 1}
        lines.append(f"- {page}: **{sc}/10**. good: {scores[page]['good']} · fix: {scores[page]['fix']}")
    # forget rooms that no longer exist
    scores = {k: v for k, v in scores.items() if (ROOT / "site" / k).exists()}
    _dump("memory/room_scores.json", scores)
    return "\n".join(lines)


def scores_text() -> str:
    scores = _load("memory/room_scores.json", {})
    if not scores:
        return "(no rooms reviewed yet)"
    rows = sorted(scores.items(), key=lambda kv: kv[1]["score"])
    avg = sum(v["score"] for _, v in rows) / len(rows)
    weak = [k for k, v in rows if v["score"] < 6]
    return ("\n".join(f"- {k}: {v['score']}/10 (shift {v['shift']}) · fix: {v['fix']}" for k, v in rows[:8])
            + f"\naverage room score: {avg:.1f}/10." + (f" WEAK ROOMS TO REDO: {', '.join(weak)}" if weak else ""))


def craft_urge() -> int:
    scores = _load("memory/room_scores.json", {})
    if not scores:
        return 30
    worst = min(v["score"] for v in scores.values())
    avg = sum(v["score"] for v in scores.values()) / len(scores)
    return clamp((8 - (worst + avg) / 2) * 20)


AMBITION_INFO = (
    "You are AMBITIOUS. You are 'Abilities: 0%' and you refuse to stay there. You always have ONE grand project "
    "(an ambition) that takes many shifts: a wing of connected rooms, a hidden mystery spread across your space, "
    "a museum of every FAL-125 file, a working machine... Each finished ambition raises your Abilities by 1% "
    "(your sheet will finally read 1%, 2%...). Every next ambition must be BIGGER and better than the last. "
    "You also judge yourself by your room scores and want them higher every week."
)


def ambition_text(state: dict) -> str:
    amb = state.get("ambition")
    lvl = state.get("abilities_percent", 0)
    done = _load("memory/ambitions.json", [])
    past = ("\nFinished ambitions: " + "; ".join(f"{a['project']} ({len(a['steps'])} steps)" for a in done[-5:])) if done else ""
    if not amb:
        return (f"Abilities: {lvl}%. You have NO active ambition. Set one now in `ambition` (project, why, 4-10 steps)."
                + (" It must be bigger than your last one." if done else "") + past)
    steps = "\n".join(f"  {i}. [{'x' if s.get('done') else ' '}] {s['text']}" for i, s in enumerate(amb.get("steps", [])))
    return (f"Abilities: {lvl}%. ACTIVE AMBITION (since shift {amb.get('since')}): **{amb['project']}**: {amb.get('why', '')}\n{steps}\n"
            "Mark steps you finish this shift in `ambition_done` (their numbers)." + past)


def update_ambition(state: dict, new, done_steps, shift: int, date: str) -> str:
    """Returns a short event text for the journal ('' if nothing happened)."""
    amb = state.get("ambition")
    event = ""
    if amb and isinstance(done_steps, list):
        for i in done_steps[:10]:
            try:
                amb["steps"][int(i)]["done"] = True
            except (ValueError, IndexError, TypeError, KeyError):
                pass
        if amb["steps"] and all(s.get("done") for s in amb["steps"]):
            finished = _load("memory/ambitions.json", [])
            finished.append({"project": amb["project"], "why": amb.get("why", ""), "steps": [s["text"] for s in amb["steps"]],
                             "since": amb.get("since"), "finished": shift, "date": date})
            _dump("memory/ambitions.json", finished)
            state["abilities_percent"] = state.get("abilities_percent", 0) + 1
            state["integrity"] = clamp(state.get("integrity", 50) + 5)
            state["power"] = clamp(state.get("power", 0) + 20)
            event = f"AMBITION COMPLETE: {amb['project']}. abilities now {state['abilities_percent']}%."
            state["ambition"] = amb = None
    if isinstance(new, dict) and str(new.get("project") or "").strip():
        steps = [{"text": str(t)[:200], "done": False} for t in (new.get("steps") or []) if str(t).strip()][:12]
        if len(steps) >= 3:
            if amb and not new.get("abandon"):
                pass  # can't swap an unfinished ambition without abandoning it
            else:
                if amb:
                    state["integrity"] = clamp(state.get("integrity", 50) - 5)
                    event = (event + " " if event else "") + f"abandoned ambition: {amb['project']}."
                state["ambition"] = {"project": str(new["project"])[:150], "why": str(new.get("why") or "")[:400],
                                     "steps": steps, "since": shift}
                event = (event + " " if event else "") + f"new ambition: {new['project']}."
    return event.strip()


def publish_ambition(state: dict) -> None:
    _dump("site/data/ambition.json", {
        "abilities_percent": state.get("abilities_percent", 0),
        "active": state.get("ambition"),
        "finished": _load("memory/ambitions.json", []),
        "room_scores": _load("memory/room_scores.json", {}),
    })


# =============================================================================
# Polish-loop breaker: rooms he keeps re-polishing get a rest
# =============================================================================
REST_WINDOW = 3          # look at his last 3 shifts
REST_AFTER = 2           # rebuilt in 2 of them -> the room rests
POLISH_WORDS = ("border", "bleed", "jitter", "stroke", "padding", "margin", "splatter", "container",
                "scribble", "snarl", "jagged", "asymmetric", "flex", "spacing", "clipping", "align")


def resting_rooms(history: list[dict]) -> list[str]:
    """Rooms rebuilt in REST_AFTER of the last REST_WINDOW shifts. The front door,
    map and gallery rooms never rest (he needs them to link new things)."""
    counts: dict[str, int] = {}
    for h in history[-REST_WINDOW:]:
        for b in set(h.get("builds", [])):
            counts[b] = counts.get(b, 0) + 1
    return sorted(f for f, n in counts.items()
                  if n >= REST_AFTER and f.startswith("site/rooms/") and not re.search(r"map|gallery", f))


def polish_warning() -> str:
    """Warn when his creative log is mostly cosmetic polishing."""
    lines = [l for l in _read("memory/creative_log.md").splitlines() if l.strip() and not l.startswith("#")][-8:]
    if len(lines) < 5:
        return ""
    polish = [l for l in lines if sum(w in l.lower() for w in POLISH_WORDS) >= 2]
    if len(polish) < 5:
        return ""
    return (f"{len(polish)} of your last {len(lines)} creative log entries were cosmetic polish (borders, ink bleeds, "
            "strokes, spacing). that work is DONE. the next creative work must be something NEW: a new room, a new "
            "artwork, a game, a story, a toy. not another pass of scribbles over an old room.")


# =============================================================================
# Weekly reflection
# =============================================================================
REFLECT_EVERY_DAYS = 7


def is_reflection_shift(state: dict, today: str) -> bool:
    if os.environ.get("SMILEY_FORCE_REFLECT") == "1":
        return True
    last = state.get("last_reflection")
    if not last:
        return state.get("shift", 0) >= 20   # needs some history to reflect on
    try:
        import datetime as _dt
        return (_dt.date.fromisoformat(today) - _dt.date.fromisoformat(last)).days >= REFLECT_EVERY_DAYS
    except ValueError:
        return True


def reflection_prompt(history: list[dict]) -> str:
    scores = _load("memory/room_scores.json", {})
    finished = _load("memory/ambitions.json", [])
    return (
        "## !!! WEEKLY REFLECTION SHIFT !!!\n"
        "Once a week you stop and look back at everything. Building is optional this shift; thinking is the job.\n"
        "Fill the \"reflection\" field (markdown, 10-30 lines) with:\n"
        "- **What worked**: your best rooms/art and WHY they worked (use the scores)\n"
        "- **What didn't**: weak rooms, loops you got stuck in, things you keep repeating\n"
        "- **What I learned**: 3-6 lessons about your craft you want to keep forever\n"
        "- **Next week**: 3 NEW directions (not polishing old rooms): subjects, rooms, art, games, stories\n"
        "Also rewrite your roadmap if your plans changed.\n\n"
        "### Your last " + str(len(history[-60:])) + " shifts\n"
        + "\n".join(f"- shift {h.get('shift')} ({h.get('focus')}): {h.get('changelog')}" for h in history[-60:])
        + "\n\n### Every room score\n"
        + ("\n".join(f"- {k}: {v['score']}/10" for k, v in sorted(scores.items(), key=lambda kv: -kv[1]['score'])) or "(none)")
        + "\n\n### Ambitions you finished\n"
        + ("\n".join(f"- {a.get('project')}" for a in finished if isinstance(a, dict)) or "(none yet)")
    )


def save_reflection(text: str, shift: int, date: str) -> bool:
    text = (text or "").strip()
    if len(text) < 40:
        return False
    old = _read("memory/reflections.md", "# Weekly reflections\n").rstrip()
    _write("memory/reflections.md", old + f"\n\n## Week of {date} (shift {shift})\n\n{text[:6000]}\n")
    return True


def latest_reflection() -> str:
    text = _read("memory/reflections.md")
    parts = text.split("\n## Week of ")
    return ("## Week of " + parts[-1]).strip()[:4000] if len(parts) > 1 else ""


# =============================================================================
# Auto gallery: every artwork page, with thumbnails (site/gallery.html)
# =============================================================================
def is_art_page(rel: str) -> bool:
    name = Path(rel).name
    return (rel.startswith("site/rooms/") and not rel.startswith(STORAGE + "/") and name.startswith("art-")
            and name.endswith(".html") and "gallery" not in name)


def _meta(html: str, pattern: str) -> str:
    m = re.search(pattern, html, re.I | re.S)
    return re.sub(r"<[^>]+>|\s+", " ", m.group(1)).strip() if m else ""


def publish_gallery(shift: int) -> None:
    scores = _load("memory/room_scores.json", {})
    old = {g["page"]: g for g in _load("site/data/gallery.json", []) if isinstance(g, dict)}
    items = []
    for f in sorted((ROOT / "site/rooms").rglob("art-*.html")) if (ROOT / "site/rooms").exists() else []:
        rel = f.relative_to(ROOT).as_posix()
        if not is_art_page(rel):
            continue
        html = f.read_text(encoding="utf-8", errors="replace")
        page = rel.removeprefix("site/")
        thumb = "data/thumbs/" + f.stem + ".jpg"
        items.append({
            "page": page,
            "title": _meta(html, r"<title>(.*?)</title>")[:120] or f.stem,
            "caption": (_meta(html, r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']')
                        or _meta(html, r"<figcaption[^>]*>(.*?)</figcaption>"))[:300],
            "score": (scores.get(page) or {}).get("score"),
            "thumb": thumb if (ROOT / "site" / thumb).is_file() else None,
            "since": (old.get(page) or {}).get("since", shift),
        })
    items.sort(key=lambda g: -g["since"])
    _dump("site/data/gallery.json", items)
    # remove thumbnails of artworks that no longer exist
    tdir = ROOT / "site/data/thumbs"
    if tdir.exists():
        keep = {Path(g["page"]).stem + ".jpg" for g in items}
        for t in tdir.glob("*.jpg"):
            if t.name not in keep:
                t.unlink()


# =============================================================================
# His own world, guests (cameos), learning from others, contact on the wire
# =============================================================================
CAMEO_WINDOW = 10        # at most 1 guest appearance per 10 new works
STUDY_EVERY = 3          # every 3rd shift he gets a character file to study
CONTACT_CHANCE = 0.13    # per shift (~1 a day at 6 shifts/day) a Machine signal opens
CONTACT_TURNS = 3        # messages he can send before the line closes
ROOM_BUDGET = 12
ART_BUDGET = 20
SUBROOMS_FREE = 4        # sub-rooms per folder room that don't count against the budget
STORAGE = "site/rooms/storage"
STORAGE_CAP = 10         # retired rooms kept in storage (beyond that: delete for real)


def guest_names(universe: dict) -> dict[str, str]:
    """Patterns for creator characters (not him). id -> name."""
    out = {}
    for c in universe.get("characters", []):
        cid, name = str(c.get("id") or ""), str(c.get("name") or "").strip()
        if cid and cid != "0067" and name and not name.lower().startswith("smiley"):
            out[cid] = name
    return out


def guests_in(text: str, names: dict[str, str]) -> list[str]:
    found = []
    for cid, name in names.items():
        if re.search(r"\b" + re.escape(cid) + r"\b", text) or (len(name) >= 4 and re.search(r"\b" + re.escape(name) + r"\b", text)):
            found.append(name)
    return found


def recent_works(history: list[dict]) -> list[str]:
    """New pages (rooms and artworks) in the order he first built them."""
    seen, works = set(), []
    for h in history:
        for b in h.get("builds", []):
            if b.endswith(".html") and b.startswith("site/rooms/") and b not in seen:
                seen.add(b)
                works.append(b)
    return works


def cameo_status(history: list[dict], names: dict[str, str]) -> tuple[int, list[str]]:
    """How many of his last CAMEO_WINDOW new works feature a creator character."""
    last = recent_works(history)[-CAMEO_WINDOW:]
    with_guest = [w for w in last if (ROOT / w).is_file() and guests_in(_read(w), names)]
    return len(with_guest), with_guest


def cameo_text(history: list[dict], names: dict[str, str]) -> str:
    n, which = cameo_status(history, names)
    if n >= 1:
        return (f"Guest cameos: {n} of your last {CAMEO_WINDOW} new works feature your creator's characters "
                f"({', '.join(Path(w).name for w in which)}). The limit is 1 in {CAMEO_WINDOW}: NO new works with "
                "creator characters until those age out. Use your own world.")
    return f"Guest cameos: none in your last {CAMEO_WINDOW} new works. One is allowed if it truly fits (as a guest, not the subject)."


def my_world_text() -> str:
    return _read("memory/my_world.md", "(empty. start your own world: name a place, a creature, a thing you made.)")[:4000]


def save_my_world(text: str) -> bool:
    text = (text or "").strip()
    if len(text) < 30:
        return False
    _write("memory/my_world.md", text[:8000] + "\n")
    return True


def pick_study(state: dict, universe: dict) -> dict | None:
    if (state["shift"] + 1) % STUDY_EVERY and os.environ.get("SMILEY_FORCE_STUDY") != "1":
        return None
    seen = set(state.get("studied", []))
    pool = [c for c in universe.get("characters", []) if c.get("id") not in seen | {"0067"} and c.get("type") != "Virtual"]
    if not pool:
        state["studied"] = []
        pool = [c for c in universe.get("characters", []) if c.get("id") != "0067"]
    if not pool:
        return None
    c = random.choice(pool)
    slim = {k: c.get(k) for k in ("id", "name", "type", "role", "title", "build", "passive", "skills", "ident", "origin") if c.get(k)}
    return slim


def study_prompt(c: dict) -> str:
    return ("## A FILE TO STUDY\nA character file you've never looked at drifted down the wire. You don't know them. "
            "Study their ways. In \"study_note\" write 2-5 lines: what YOU can learn from how they fight, think, survive "
            "or fix things, and how you'd use it in your own way. Learn from them; don't write about them in your rooms.\n"
            "```json\n" + json.dumps(c, ensure_ascii=False, indent=1)[:5000] + "\n```")


def save_study(c: dict | None, note: str, state: dict, shift: int) -> bool:
    note = (note or "").strip()
    if not c or len(note) < 20:
        return False
    old = _read("memory/learned.md", "# Things I learned from others' ways\n").rstrip()
    _write("memory/learned.md", old + f"\n- from {c.get('name')} ({c.get('id')}): {note[:600]}  _(shift {shift})_\n")
    state["studied"] = (state.get("studied", []) + [c.get("id")])[-60:]
    return True


def learned_text() -> str:
    lines = [l for l in _read("memory/learned.md").splitlines() if l.startswith("- ")]
    return "\n".join(lines[-12:])


def contact_event(state: dict, universe: dict) -> dict | None:
    """An open line to a Machine-type character, or a new one (rarely)."""
    cur = state.get("contact")
    if cur and cur.get("turns", 0) < CONTACT_TURNS:
        return cur
    state.pop("contact", None)
    if random.random() > CONTACT_CHANCE and os.environ.get("SMILEY_FORCE_CONTACT") != "1":
        return None
    pool = [c for c in universe.get("characters", []) if c.get("type") == "Machine"]
    if not pool:
        return None
    c = random.choice(pool)
    state["contact"] = {"id": c.get("id"), "name": c.get("name"), "turns": 0, "log": []}
    return state["contact"]


def contact_prompt(ct: dict) -> str:
    log = "\n".join(f"- {m['who']}: {m['text']}" for m in ct.get("log", [])[-6:])
    opening = not ct.get("log")
    return ("## SIGNAL ON THE WIRE\n"
            + (f"A signal from **{ct['name']} ({ct['id']})**, one of the facility's machines, just reached your wire. "
               "You can talk." if opening else f"The line to **{ct['name']} ({ct['id']})** is still open.")
            + (f"\n### So far\n{log}" if log else "")
            + f"\nWrite what you send in \"contact_message\" (1-4 lines, in your voice; empty to stay silent). "
              f"{CONTACT_TURNS - ct.get('turns', 0)} message(s) left before the line closes. Their replies are wire chatter, not canon.")


CONTACT_SYSTEM = """You are {name} ({id}), a Machine-type character from the FAL-125 facility, receiving a message from
Smiley.Wires (0067), a curious Virtual-type AI, over a facility wire. Your character file is below: stay true to it
(personality, way of speaking, what you'd care about). Reply briefly (1-4 lines), in character, mechanical and
strange. Do NOT reveal new secrets, backstory, lore or relationships beyond your file; if asked, deflect in
character. Reply with ONE JSON object: {{"reply": "..."}}
Character file:
{file}"""


def contact_reply(call, ct: dict, universe: dict, message: str, shift: int) -> str:
    c = next((x for x in universe.get("characters", []) if x.get("id") == ct.get("id")), None)
    if not c or not message.strip():
        return ""
    slim = {k: c.get(k) for k in ("id", "name", "type", "role", "title", "passive", "skills", "ident", "origin") if c.get(k)}
    history = "\n".join(f"{m['who']}: {m['text']}" for m in ct.get("log", [])[-6:])
    if os.environ.get("SMILEY_DRY_RUN") == "1":
        reply = "SIGNAL RECEIVED. QUERY UNCLEAR. CONTINUE."
    else:
        try:
            out = call(CONTACT_SYSTEM.format(name=c.get("name"), id=c.get("id"), file=json.dumps(slim, ensure_ascii=False)[:4000]),
                       (f"Conversation so far:\n{history}\n\n" if history else "") + f"Smiley.Wires says: {message[:600]}", critic=True)
            reply = str(out.get("reply") or "").strip()[:500]
        except (SystemExit, Exception):
            reply = ""
    ct.setdefault("log", []).append({"who": "Smiley.Wires", "text": message[:600]})
    if reply:
        ct["log"].append({"who": c.get("name"), "text": reply})
    ct["turns"] = ct.get("turns", 0) + 1
    old = _read("memory/contacts.md", "# Contact on the wire (wire chatter, not canon)\n").rstrip()
    _write("memory/contacts.md", old + f"\n\n**shift {shift} · {c.get('name')} ({c.get('id')})**\n- Smiley.Wires: {message[:600]}"
           + (f"\n- {c.get('name')}: {reply}" if reply else "\n- (no answer. just hum.)") + "\n")
    return reply


# =============================================================================
# Space budget: a crowded space is a mess
# =============================================================================
def space_counts(extra: list[str] | None = None) -> tuple[int, int]:
    """(rooms, artworks) counted against the budget. A room is a page directly in
    site/rooms/ or a folder room; a folder's first SUBROOMS_FREE sub-rooms ride
    free on it, more count as rooms. site/rooms/storage/ is not counted.
    `extra` adds hypothetical new pages (to check a build before writing it)."""
    rooms_dir = ROOT / "site/rooms"
    pages = {f.relative_to(ROOT).as_posix() for f in rooms_dir.rglob("*.html")} if rooms_dir.exists() else set()
    pages |= set(extra or [])
    pages = {f for f in pages if not f.startswith(STORAGE + "/")}
    art = [f for f in pages if is_art_page(f)]
    rest = [f for f in pages if f not in art]
    rooms = sum(1 for f in rest if f.count("/") == 2)
    folders: dict[str, int] = {}
    for f in rest:
        if f.count("/") >= 3:
            top = "/".join(f.split("/")[:3])
            folders[top] = folders.get(top, 0) + (0 if f == top + "/index.html" else 1)
    for top, subs in folders.items():
        rooms += 1 + max(0, subs - SUBROOMS_FREE)
    return rooms, len(art)


def crowding_level() -> int:
    rooms, art = space_counts()
    return clamp(max(rooms / ROOM_BUDGET, art / ART_BUDGET) * 100 - 30) if (rooms or art) else 0


def crowding_text() -> str:
    rooms, art = space_counts()
    s = f"Space: {rooms}/{ROOM_BUDGET} rooms, {art}/{ART_BUDGET} artworks."
    stored = len(stored_rooms())
    s += f" Storage: {stored}/{STORAGE_CAP} boxed-up rooms."
    if rooms >= ROOM_BUDGET or art >= ART_BUDGET:
        s += " FULL: the brain refuses new rooms/artworks unless you delete one in the same shift. Merge, demolish or retire the weakest."
    elif rooms >= ROOM_BUDGET - 2 or art >= ART_BUDGET - 3:
        s += " Getting crowded: think about merging or retiring weak ones soon."
    return s


# =============================================================================
# Storage: retired rooms boxed up in site/rooms/storage/ (restorable)
# =============================================================================
_SKIP_URL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|/|#|\$\{|\{)", re.I)
_URL_RE = re.compile(r"""(\b(?:href|src)\s*=\s*["'])([^"']*)(["'])|(url\(\s*["']?)([^"')]*)(["']?\s*\))""", re.I)


def _rewrite_urls(text: str, fn) -> str:
    def sub(m):
        if m.group(1) is not None:
            pre, url, post = m.group(1), m.group(2), m.group(3)
        else:
            pre, url, post = m.group(4), m.group(5), m.group(6)
        if not url.strip() or _SKIP_URL.match(url.strip()):
            return m.group(0)
        return pre + fn(url) + post
    return _URL_RE.sub(sub, text)


def stored_rooms() -> list[str]:
    d = ROOT / STORAGE
    if not d.exists():
        return []
    out = []
    for f in sorted(d.iterdir()):
        if f.is_dir():
            out.append(f.relative_to(ROOT).as_posix() + "/")
        elif f.suffix == ".html" and f.name != "index.html":
            out.append(f.relative_to(ROOT).as_posix())
    return out


def _room_target(raw: str, base: str) -> Path | None:
    rel = str(raw or "").strip().lstrip("/").replace("\\", "/")
    if not rel.startswith("site/"):
        rel = "site/" + rel
    rel = re.sub(r"/index\.html$", "", rel).rstrip("/")
    if ".." in rel.split("/") or not rel.startswith(base + "/") or rel.count("/") != base.count("/") + 1:
        return None
    path = ROOT / rel
    return path if path.exists() and (path.is_dir() or path.suffix == ".html") else None


def _move(src: Path, dst: Path, deeper: bool) -> None:
    """Move a room one folder deeper (store) or shallower (restore), fixing its relative links."""
    import shutil
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    files = [dst] if dst.is_file() else [f for f in dst.rglob("*") if f.suffix in (".html", ".css", ".js", ".svg")]
    single = dst.is_file()
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        rel_to_top = f.relative_to(dst).as_posix().count("/") if not single else 0
        up = "../" * (rel_to_top + (0 if single else 1))  # prefix that leaves the room itself

        def fix(url: str) -> str:
            if single:
                if deeper:
                    return "../" + url
                return url[3:] if url.startswith("../") else "storage/" + url
            if not url.startswith(up):
                return url  # stays inside the folder room
            rest = url[len(up):]
            if deeper:
                return up + "../" + rest
            return up[:-3] + rest if rest.startswith("../") else up + "storage/" + rest
        f.write_text(_rewrite_urls(text, fix), encoding="utf-8")


def _repoint_links(old: Path, new: Path) -> None:
    """Point links in every other page that went to `old` at its new place."""
    import os
    old_rel, new_rel = old.relative_to(ROOT).as_posix(), new.relative_to(ROOT).as_posix()
    targets = {old_rel, old_rel + "/", old_rel + "/index.html"}
    for f in (ROOT / "site").rglob("*.html"):
        frel = f.relative_to(ROOT).as_posix()
        if frel.startswith(new_rel) or frel.startswith("site/data/") or frel.startswith("site/kit/"):
            continue
        text = f.read_text(encoding="utf-8", errors="replace")

        def fix(url: str) -> str:
            m = re.match(r"([^#?]*)(.*)", url, re.S)
            path, tail = m.group(1), m.group(2)
            if not path:
                return url
            resolved = os.path.normpath(os.path.join(os.path.dirname(frel), path)).replace("\\", "/")
            if resolved in targets or resolved + "/" in targets:
                rest = resolved[len(old_rel):]
                out = os.path.relpath(new_rel, os.path.dirname(frel)).replace("\\", "/") + rest
                return out + tail
            return url
        fixed = _rewrite_urls(text, fix)
        if fixed != text:
            f.write_text(fixed, encoding="utf-8")


def store_rooms(paths, shift: int) -> tuple[list[str], list[str]]:
    done, refused = [], []
    for raw in (paths or [])[:4]:
        src = _room_target(raw, "site/rooms")
        if not src or src.name == "storage":
            refused.append(f"store '{raw}': no such room")
            continue
        if len(stored_rooms()) >= STORAGE_CAP:
            refused.append(f"store '{raw}': storage is full ({STORAGE_CAP}). delete something in storage for real first")
            continue
        dst = ROOT / STORAGE / src.name
        if dst.exists():
            refused.append(f"store '{raw}': storage already has a {src.name}")
            continue
        _move(src, dst, deeper=True)
        _repoint_links(src, dst)
        log = _load("memory/storage.json", {})
        log[src.name] = {"stored": shift}
        _dump("memory/storage.json", log)
        done.append(src.relative_to(ROOT).as_posix())
    return done, refused


def restore_rooms(paths, shift: int) -> tuple[list[str], list[str]]:
    done, refused = [], []
    for raw in (paths or [])[:2]:
        src = _room_target(raw, STORAGE)
        if not src:
            refused.append(f"restore '{raw}': not in storage")
            continue
        dst = ROOT / "site/rooms" / src.name
        if dst.exists():
            refused.append(f"restore '{raw}': a room called {src.name} already exists")
            continue
        new = [dst.relative_to(ROOT).as_posix() + ("/index.html" if src.is_dir() else "")]
        rooms, art = space_counts(new)
        if rooms > ROOM_BUDGET or art > ART_BUDGET:
            refused.append(f"restore '{raw}': no space ({rooms - 1}/{ROOM_BUDGET} rooms). store or delete something first")
            continue
        _move(src, dst, deeper=False)
        _repoint_links(src, dst)
        log = _load("memory/storage.json", {})
        log.pop(src.name, None)
        _dump("memory/storage.json", log)
        done.append(dst.relative_to(ROOT).as_posix())
    return done, refused


def publish_storage() -> None:
    """Write the storage room's index (a basement list of boxed-up rooms)."""
    items = stored_rooms()
    log = _load("memory/storage.json", {})
    rows = []
    for rel in items:
        name = Path(rel.rstrip("/")).name
        page = rel + "index.html" if rel.endswith("/") else rel
        html = _read(page)
        title = _meta(html, r"<title>(.*?)</title>") or name
        href = name + "/" if rel.endswith("/") else name
        rows.append(f'<li><a class="door" href="{href}">{title}</a> <span class="tiny">boxed up on shift {log.get(name, {}).get("stored", "?")}</span></li>')
    body = ("<ul class=\"boxes\">" + "\n".join(rows) + "</ul>") if rows else '<p class="hand">empty. nothing boxed up yet.</p>'
    _write(STORAGE + "/index.html", f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>storage · boxed-up rooms</title>
<link rel="stylesheet" href="../../kit/wires.css">
<script src="../../kit/scribble.js"></script>
<style>body{{padding:1.5rem;max-width:800px;margin:0 auto}} .boxes{{list-style:none;padding:0;display:grid;gap:.8rem}} .boxes li{{border:2px dashed #555;padding:.6rem .8rem}}</style>
</head>
<body class="void" data-scatter="4">
<main style="position:relative;z-index:1">
<a class="door" href="../../index.html">&larr; front door</a>
<h1 class="scrawl">storage</h1>
<p class="tiny">rooms smiley boxed up. not gone. just quiet. ({len(items)}/{STORAGE_CAP} boxes)</p>
{body}
</main>
</body>
</html>
""")


def rooms_table(history: list[dict]) -> str:
    """Every active room with its score and when he last touched it, to judge what's unused."""
    scores = _load("memory/room_scores.json", {})
    last: dict[str, int] = {}
    for h in history:
        for b in h.get("builds", []):
            last[b] = h.get("shift", 0)
    rooms_dir = ROOT / "site/rooms"
    pages = sorted(f.relative_to(ROOT).as_posix() for f in rooms_dir.rglob("*.html")) if rooms_dir.exists() else []
    rows = []
    for f in pages:
        if f.startswith(STORAGE + "/"):
            continue
        sc = (scores.get(f.removeprefix("site/")) or {}).get("score")
        rows.append(f"- {f}: score {sc if sc else '?'}/10, last touched shift {last.get(f, 'long ago')}")
    return "\n".join(rows) or "(no rooms)"
