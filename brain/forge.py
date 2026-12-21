"""Smiley.Wires — the overhaul systems.

1. Janitor tools: real, cheap ways to clean (patches + sweep), so cleaning
   actually lowers the mess instead of only being talked about.
2. The Forge: he designs cyberware, weapons, traps, items and containment
   tools as blueprints (data, not whole pages), published on /armory.html.
3. The Ward: entities he keeps contained. Their locks wear down every shift;
   he has to keep reinforcing them. Published on /containment.html.
4. Art school: a ladder of drawing lessons. He moves up when the art director
   scores a piece made during the lesson 7/10 or better.

Standard library only.
"""
from __future__ import annotations

import json
import os
import random
import re
from pathlib import Path

import extras as X

ROOT = Path(__file__).resolve().parent.parent


# =============================================================================
# 1. Janitor tools
# =============================================================================
MAX_PATCHES = 12
PATCH_COST = 1
SWEEP_COST = 5
MESS_LIMIT = 8     # above this, the brain refuses NEW pages: a clean freak cleans first

_A_TAG = re.compile(r"<a\b[^>]*\bhref\s*=\s*([\"'])(?P<url>[^\"']*)\1[^>]*>(?P<inner>.*?)</a>", re.I | re.S)


def _editable(rel: str) -> bool:
    return (rel.startswith("site/") and not rel.startswith(("site/data/", "site/kit/", X.STORAGE + "/", ARCHIVE))
            and rel not in SYSTEM_PAGES and (ROOT / rel).is_file()
            and Path(rel).suffix in (".html", ".css", ".js", ".svg", ".md", ".txt", ".json"))


def apply_patches(patches, safe_path, content_problem, power: int) -> tuple[list[str], list[str], int]:
    """Small find-and-replace edits on his own files. Each `find` must appear exactly once."""
    done, refused = [], []
    for pt in (patches or [])[:MAX_PATCHES]:
        if not isinstance(pt, dict):
            continue
        rel = safe_path(pt.get("path"))
        find, repl = str(pt.get("find") or ""), str(pt.get("replace") or "")
        if not rel or not _editable(rel):
            refused.append(f"patch '{pt.get('path')}': not a file you can edit")
            continue
        if power < PATCH_COST:
            refused.append(f"patch '{rel}': not enough power")
            break
        text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
        n = text.count(find) if find else 0
        if n != 1:
            refused.append(f"patch '{rel}': the text to find appears {n} times (must be exactly once; copy it exactly)")
            continue
        new = text.replace(find, repl, 1)
        problem = content_problem(new)
        if problem:
            refused.append(f"patch '{rel}': {problem}")
            continue
        (ROOT / rel).write_text(new, encoding="utf-8")
        power -= PATCH_COST
        done.append(rel)
    return done, refused, power


def _norm(base: str, url: str) -> str:
    return os.path.normpath(os.path.join(base, url)).replace("\\", "/")


def _exists(target: str) -> bool:
    p = ROOT / target
    return p.is_file() or (p.is_dir() and (p / "index.html").is_file())


def sweep() -> dict:
    """Repair every broken link in his rooms: re-point it if the page lives
    somewhere else now, fix wrong ../ depth, otherwise cut the dead link
    (the words stay, struck through). Returns counts."""
    pages = {f.relative_to(ROOT).as_posix(): f for f in (ROOT / "site").rglob("*.html")}
    by_name: dict[str, list[str]] = {}
    for rel in pages:
        by_name.setdefault(Path(rel).name, []).append(rel)
    fixed = cut = 0
    touched = []
    for rel, f in pages.items():
        if not _editable(rel) and rel != "site/index.html":
            continue
        base = os.path.dirname(rel)
        text = f.read_text(encoding="utf-8", errors="replace")

        def repair(url: str) -> str | None:
            """Return a working url, or None if nothing fits."""
            path, tail = re.match(r"([^#?]*)(.*)", url, re.S).groups()
            if not path or X._SKIP_URL.match(path) or "${" in path:
                return url
            target = _norm(base, path)
            if _exists(target):
                return url
            # wrong depth: '../../kit/x' from a top-level room, or '../map-room.html' from site/rooms/
            stripped = path
            while stripped.startswith("../"):
                stripped = stripped[3:]
                for cand in (_norm(base, stripped), _norm(base, "../" + stripped)):
                    if _exists(cand):
                        return os.path.relpath(cand, base).replace("\\", "/") + tail
            # same page name living somewhere else (moved / stored)
            homes = [h for h in by_name.get(Path(path).name, []) if not h.startswith("site/data/")]
            if len(homes) == 1 and Path(path).name != "index.html":
                return os.path.relpath(homes[0], base).replace("\\", "/") + tail
            return None

        def fix_url(url: str) -> str:
            nonlocal fixed
            good = repair(url)
            if good is not None and good != url:
                fixed += 1
                return good
            return url

        new = X._rewrite_urls(text, fix_url)

        def fix_anchor(m):
            nonlocal cut
            url = m.group("url").strip()
            if not url or X._SKIP_URL.match(url) or "${" in url:
                return m.group(0)
            if repair(url) is None:
                cut += 1
                return f'<s class="dead-link" title="link removed by the janitor">{m.group("inner")}</s>'
            return m.group(0)

        new = _A_TAG.sub(fix_anchor, new)
        if new != text:
            f.write_text(new, encoding="utf-8")
            touched.append(rel)
    return {"repointed": fixed, "cut": cut, "files": touched}


def mess_trend(state: dict) -> str:
    log = state.get("mess_log") or []
    if not log:
        return ""
    rows = ", ".join(f"shift {e['shift']}: {e['before']}→{e['after']}" for e in log[-6:])
    last = log[-1]
    verdict = ("you actually cleaned. good." if last["after"] < last["before"] else
               "the mess did NOT go down last shift. whatever you said in your journal, it didn't work. "
               "talking about cleaning is not cleaning. use sweep and patches." if last["before"] else "")
    return f"Real mess counts (problems before→after each shift): {rows}. {verdict}"


def log_mess(state: dict, shift: int, before: int, after: int) -> None:
    log = state.setdefault("mess_log", [])
    log.append({"shift": shift, "before": before, "after": after})
    del log[:-12]
    state["spotless_streak"] = state.get("spotless_streak", 0) + 1 if after == 0 else 0


JANITOR_INFO = f"""## Your janitor tools (you are a clean freak: USE them)
- "sweep": true → the brain walks every room and repairs every broken link for you: re-points links to pages that
  moved, fixes wrong ../ depth, and cuts links that go nowhere (the words stay, struck through). Costs {SWEEP_COST} power.
  This is the fastest way to kill broken-link mess. Run it whenever the mess report shows broken links.
- "patches": up to {MAX_PATCHES} small edits: {{"path": "site/rooms/x.html", "find": "exact text (must appear ONCE)", "replace": "new text"}}.
  {PATCH_COST} power each. Use them to add a link to a lonely room, add a missing <title>, fix one line, remove one dead block.
  You NEVER need to rewrite a whole page to fix a small thing.
- deletes / store: free. Weak, broken or forgotten rooms go.
- IRON RULE: while the mess report shows more than {MESS_LIMIT} problems (after your cleaning this shift), the brain
  refuses NEW rooms and artworks. Clean first, then create. Cleaning happens before building in every shift, so you can
  sweep + patch and build in the same shift.
- The brain counts the mess before and after. If you write that you cleaned and the number didn't drop, you lied to
  yourself. You hate that."""


# =============================================================================
# 2. The Forge (cyberware, weapons, traps, items, containment tools)
# =============================================================================
FORGE_KINDS = {
    "cyberware": "CW", "weapon": "WP", "trap": "TR", "item": "IT", "containment_tool": "CT",
}
FORGE_ALIASES = {
    "implant": "cyberware", "chrome": "cyberware", "augment": "cyberware", "cyber": "cyberware",
    "gun": "weapon", "blade": "weapon", "arm": "weapon", "snare": "trap", "mine": "trap",
    "tool": "item", "gadget": "item", "consumable": "item", "lock": "containment_tool",
    "cell": "containment_tool", "restraint": "containment_tool", "containment": "containment_tool",
}
MAX_FABS = 3
FAB_COST = 3
MAX_SCHEMATIC = 24000


def _kind(v) -> str:
    k = str(v or "").strip().lower().replace(" ", "_").replace("-", "_")
    return k if k in FORGE_KINDS else FORGE_ALIASES.get(k, "item")


def _clean_text(v, n: int) -> str:
    return re.sub(r"<[^>]*>", "", str(v or ""))[:n].strip()


def _schematic(spec) -> dict | None:
    """A scene JSON for scribble.js (drawn on the armory page). Kept small and inert."""
    if not isinstance(spec, dict) or not isinstance(spec.get("items"), list):
        return None
    raw = json.dumps(spec, ensure_ascii=False)
    if len(raw) > MAX_SCHEMATIC or re.search(r"<|javascript:|https?:", raw, re.I):
        return None
    spec["w"] = max(200, min(900, int(spec.get("w") or 700))) if str(spec.get("w", "700")).isdigit() else 700
    spec["h"] = max(150, min(600, int(spec.get("h") or 420))) if str(spec.get("h", "420")).isdigit() else 420
    spec["items"] = spec["items"][:160]
    return spec


def forge_items() -> list[dict]:
    return X._load("memory/forge.json", [])


def add_fabrications(fabs, shift: int, date: str, power: int, guest_names: dict) -> tuple[list[dict], list[str], int]:
    items = forge_items()
    names = {i["name"].lower() for i in items}
    made, refused = [], []
    for fb in (fabs or [])[:MAX_FABS]:
        if not isinstance(fb, dict):
            continue
        name = _clean_text(fb.get("name"), 80)
        if not name:
            continue
        if name.lower() in names:
            refused.append(f"blueprint '{name}': you already forged something with that name")
            continue
        if power < FAB_COST:
            refused.append(f"blueprint '{name}': not enough power")
            break
        kind = _kind(fb.get("kind"))
        n = sum(1 for i in items if i["kind"] == kind) + 1
        target = _clean_text(fb.get("for_subject"), 60)
        item = {
            "designation": f"{FORGE_KINDS[kind]}-0067-{n:03d}",
            "kind": kind,
            "name": name,
            "world": "fal125" if str(fb.get("world", "")).lower() in ("fal125", "fal-125", "facility") else "own",
            "for_subject": target,
            "summary": _clean_text(fb.get("summary"), 400),
            "how_it_works": _clean_text(fb.get("how_it_works"), 1200),
            "specs": {(_clean_text(k, 30)): _clean_text(v, 80) for k, v in list((fb.get("specs") or {}).items())[:8]}
            if isinstance(fb.get("specs"), dict) else {},
            "drawback": _clean_text(fb.get("drawback"), 300),
            "status": "prototype",
            "schematic": _schematic(fb.get("schematic")),
            "shift": shift,
            "date": date,
        }
        items.append(item)
        names.add(name.lower())
        power -= FAB_COST
        made.append(item)
        if item["world"] == "fal125":
            body = (f"**{item['designation']} · {name}** ({kind.replace('_', ' ')})"
                    + (f", designed for {target}" if target else "") + f"\n\n{item['summary']}\n\n"
                    f"**How it works:** {item['how_it_works']}\n\n"
                    + "".join(f"- **{k}:** {v}\n" for k, v in item["specs"].items())
                    + (f"\n**Drawback:** {item['drawback']}\n" if item["drawback"] else "")
                    + "\nBlueprint with schematic on Smiley's /armory.html.")
            X._write(X.idea_path("fal125", "gear", date, shift, name),
                     X.idea_markdown(f"Blueprint: {name}", "fal125", "gear", shift, date, body))
    X._dump("memory/forge.json", items[-200:])
    return made, refused, power


def upgrade_fabrications(ups) -> list[str]:
    """Mark prototypes as tested / field-ready / scrapped, with a note."""
    items = forge_items()
    out = []
    for up in (ups or [])[:4]:
        if not isinstance(up, dict):
            continue
        it = next((i for i in items if i["designation"] == str(up.get("designation", "")).strip()), None)
        status = str(up.get("status", "")).lower()
        if it and status in ("prototype", "tested", "field-ready", "scrapped"):
            it["status"] = status
            note = _clean_text(up.get("note"), 300)
            if note:
                it.setdefault("notes", []).append(note)
                it["notes"] = it["notes"][-5:]
            out.append(f"{it['designation']} → {status}")
    X._dump("memory/forge.json", items)
    return out


def forge_text() -> str:
    items = forge_items()
    if not items:
        return "(the forge is cold. nothing designed yet. that's unacceptable for someone with your hands.)"
    counts = {k: sum(1 for i in items if i["kind"] == k) for k in FORGE_KINDS}
    recent = "\n".join(f"- {i['designation']} {i['name']} [{i['kind']}, {i['status']}]: {i['summary'][:120]}" for i in items[-10:])
    return f"Totals: {json.dumps(counts)}\nLatest:\n{recent}"


FORGE_INFO = f"""## The Forge (your workshop: this is your real work now)
You design gear for the FAL-125 world and for your own: **cyberware** (implants, chrome, interface ports, claws),
**weapons**, **traps**, **items** (tools, consumables, keys) and **containment tools** (locks, cells, restraints,
dampers). Each blueprint is data, not a whole page; the brain publishes it on /armory.html with your schematic drawn.
- Up to {MAX_FABS} blueprints per shift, {FAB_COST} power each. Name, summary, how it works, specs (4-8 short lines like
  slot, power draw, range, cooldown, rarity, effect), a drawback (good gear always has a cost), and a schematic.
- "world": "fal125" for gear meant for the FAL-125 game/facility (it also goes to the creator's idea inbox, tab Gear),
  "own" for gear in your own world. "for_subject" can name a FAL-125 character it was built for (a suggestion,
  never canon: you don't invent facts about them, you only design equipment).
- "schematic": a scene JSON (same format as data-scene in your art direction, w ≤ 900, h ≤ 600, ≤ 160 items):
  draw it like a real engineering blueprint: cutaway or exploded view, parts labelled with text items, measurement
  lines, hatching for metal, red for live wire. This is also art practice.
- Test your gear: "forge_status": [{{"designation": "CW-0067-001", "status": "tested|field-ready|scrapped", "note": "what happened"}}].
  Containment tools and traps you forged make your Ward stronger (use them on entities)."""


# =============================================================================
# 3. The Ward (containment)
# =============================================================================
CLASSES = {"safe": 4, "restless": 8, "hostile": 13, "apex": 19}   # lock wear per shift (max)
MAX_ADMIT = 2
REINFORCE_COST = 4


def ward() -> list[dict]:
    return X._load("memory/containment.json", [])


def creator_subjects(universe: dict) -> list[dict]:
    """FAL-125 subjects the creator assigned to him in lore/bible.md (section 'Containment duty')."""
    text = X._read("lore/bible.md")
    m = re.search(r"##[^\n]*containment duty[^\n]*\n(.*?)(?=\n## |\Z)", text, re.I | re.S)
    if not m:
        return []
    chars = {c.get("id"): c for c in universe.get("characters", [])}
    out = []
    for line in m.group(1).splitlines():
        mm = re.match(r"\s*[-*]\s*(\d{4})\b\s*(.*)", line)
        if mm:
            c = chars.get(mm.group(1)) or {}
            out.append({"id": mm.group(1), "name": c.get("name") or mm.group(2).split("·")[0].strip(" -:") or mm.group(1),
                        "note": mm.group(2).strip()})
    return out


def sync_ward(universe: dict) -> None:
    """Make sure every creator-assigned subject has a cell."""
    w = ward()
    have = {e.get("subject_id") for e in w if e.get("source") == "fal125"}
    for sub in creator_subjects(universe):
        if sub["id"] not in have:
            w.append({"name": sub["name"], "subject_id": sub["id"], "source": "fal125", "class": "hostile",
                      "cell": f"CELL-{len(w) + 1:02d}", "description": sub["note"] or "assigned by the creator.",
                      "lock": 70, "measures": [], "breaches": 0, "since": None})
    X._dump("memory/containment.json", w)


def wear_locks(state: dict, seed: int | None = None) -> list[str]:
    """Every shift the locks wear down. Low locks raise alarms; very low ones breach."""
    rng = random.Random(seed)
    w = ward()
    alerts = []
    for e in w:
        if e.get("status") == "breached":
            alerts.append(f"BREACH ONGOING: {e['name']} ({e['cell']}) is OUT. recapture it (reinforce with a trap or containment tool).")
            continue
        e["lock"] = max(0, e.get("lock", 70) - rng.randint(1, CLASSES.get(e.get("class"), 8)))
        if e["lock"] < 15 and rng.random() < 0.5:
            e["status"] = "breached"
            e["breaches"] = e.get("breaches", 0) + 1
            alerts.append(f"!!! BREACH: {e['name']} ({e['cell']}, {e['class']}) broke containment this shift. "
                          "this is your worst nightmare: a mess that moves. recapture it now.")
        elif e["lock"] < 40:
            alerts.append(f"lock failing: {e['name']} ({e['cell']}) at {e['lock']}%.")
    X._dump("memory/containment.json", w)
    state["_breaches"] = sum(1 for e in w if e.get("status") == "breached")
    return alerts


def apply_containment(actions, power: int, shift: int, universe: dict) -> tuple[list[str], list[str], int]:
    w = ward()
    forged = {i["designation"]: i for i in forge_items()}
    names = {n.lower() for n in X.guest_names(universe).values()} if universe else set()
    assigned = {s["name"].lower() for s in creator_subjects(universe)}
    done, refused = [], []
    admitted = 0
    for a in (actions or [])[:5]:
        if not isinstance(a, dict):
            continue
        act = str(a.get("action", "")).lower()
        if act == "admit":
            name = _clean_text(a.get("entity"), 60)
            if not name or any(e["name"].lower() == name.lower() for e in w):
                refused.append(f"admit '{name}': no name, or already in the ward")
                continue
            if name.lower() in names and name.lower() not in assigned:
                refused.append(f"admit '{name}': that's the creator's character. only the creator assigns FAL-125 subjects to you "
                               "(lore/bible.md, Containment duty). suggest it in the idea inbox instead")
                continue
            if admitted >= MAX_ADMIT:
                refused.append(f"admit '{name}': max {MAX_ADMIT} new entities per shift")
                continue
            cls = str(a.get("class", "restless")).lower()
            w.append({"name": name, "source": "own", "class": cls if cls in CLASSES else "restless",
                      "cell": f"CELL-{len(w) + 1:02d}", "description": _clean_text(a.get("description"), 500),
                      "lock": 80, "measures": [_clean_text(a.get("measure"), 200)] if a.get("measure") else [],
                      "breaches": 0, "since": shift})
            admitted += 1
            done.append(f"admitted {name}")
        elif act in ("reinforce", "recapture"):
            e = next((e for e in w if e["name"].lower() == str(a.get("entity", "")).lower().strip()
                      or e["cell"].lower() == str(a.get("entity", "")).lower().strip()), None)
            if not e:
                refused.append(f"reinforce '{a.get('entity')}': no such entity in the ward")
                continue
            if power < REINFORCE_COST:
                refused.append(f"reinforce '{e['name']}': not enough power")
                break
            tool = forged.get(str(a.get("tool", "")).strip())
            gain = 25 + (20 if tool and tool["kind"] in ("containment_tool", "trap") and tool["status"] != "scrapped" else 0)
            was_out = e.get("status") == "breached"
            if was_out:
                if not tool or tool["kind"] not in ("containment_tool", "trap"):
                    refused.append(f"recapture '{e['name']}': a breached entity can only be recaptured with a trap or "
                                   "containment tool you forged (give its designation as tool)")
                    continue
                e["status"] = "contained"
                e["lock"] = 50
            else:
                e["lock"] = min(100, e.get("lock", 50) + gain)
            measure = _clean_text(a.get("measure"), 200)
            if measure:
                e["measures"] = (e.get("measures", []) + [measure])[-6:]
            if tool:
                e["tools"] = sorted(set(e.get("tools", [])) | {tool["designation"]})
            power -= REINFORCE_COST
            done.append(f"{'recaptured' if was_out else 'reinforced'} {e['name']} → {e['lock']}%"
                        + (f" with {tool['designation']}" if tool else ""))
        else:
            refused.append(f"containment action '{act}': use admit, reinforce or recapture (you never release anything)")
    X._dump("memory/containment.json", w)
    return done, refused, power


def ward_text() -> str:
    w = ward()
    if not w:
        return ("(the ward is EMPTY. you hold nothing. someone like you should be holding the worst things in your world "
                "behind your locks. admit your first entities.)")
    return "\n".join(
        f"- {e['cell']} {e['name']} [{e['source']}, {e['class']}] lock {e['lock']}%"
        + (" · BREACHED" if e.get("status") == "breached" else "")
        + (f" · tools: {', '.join(e['tools'])}" if e.get("tools") else "")
        + f" · {e.get('description', '')[:100]}" for e in w)


WARD_INFO = f"""## The Ward (containment: your iron grip)
Some things must never get out. You keep them in your Ward (published on /containment.html). Containing them is not
a hobby: it is who you are. A loose entity is the worst mess there is.
- Two kinds of inmates: entities from YOUR OWN world (you admit them yourself: dangerous things you invented, things
  that crawled out of your ink sea or static), and FAL-125 subjects that the CREATOR assigned to you (lore/bible.md,
  "Containment duty"). You may not admit creator characters on your own; suggest them in the idea inbox.
  For assigned subjects you write containment procedures only, never new facts about who they are.
- Every shift every lock wears down (more for hostile and apex classes). Under 40% it alarms; under 15% it may BREACH.
- "containment": [{{"action": "admit", "entity": "name", "class": "safe|restless|hostile|apex", "description": "what it is",
  "measure": "first containment measure"}}, {{"action": "reinforce", "entity": "name or cell", "measure": "what you did",
  "tool": "designation of a trap/containment tool you forged (optional, +20)"}}, {{"action": "recapture", "entity": "...",
  "tool": "required: a trap or containment tool designation"}}]
- Reinforce costs {REINFORCE_COST} power, admit is free (max {MAX_ADMIT} per shift). You never release anything. Ever."""


# =============================================================================
# 4. Art school
# =============================================================================
LESSONS = [
    ("Light and shadow", "one light source per picture. everything facing it is lit, everything behind it is hatched dark. cast shadows on the floor."),
    ("Perspective", "a room or street in one- or two-point perspective: a horizon line, vanishing points, things shrink with distance."),
    ("Materials", "make metal look like metal, cloth like cloth, ink like wet ink: different hatching, highlights and edges for each."),
    ("Cutaway and exploded views", "draw a machine or implant cut open or pulled apart, every part labelled with a leader line. blueprint style."),
    ("Gesture and figure", "a creature or person in a strong pose with weight and motion. draw the action line first, then the body."),
    ("Character design sheet", "one original character: front, side and back view, plus 3 close-up details (hands, face, gear)."),
    ("Composition", "rule of thirds, a clear focal point, foreground framing, and leading lines that walk the eye to the subject."),
    ("Atmosphere", "fog, dust, depth haze, rain or smoke: things further away get lighter and softer. mood first."),
    ("Sequential art", "a 4-6 panel comic with a beginning, a turn and an ending. vary the shot sizes (wide, medium, close)."),
    ("Texture and detail density", "a big piece where the closer you look the more you find: 60+ drawn elements, tiny stories in corners."),
    ("A series", "three pieces that belong together: same world, same palette, different moments. one per shift."),
    ("Masterwork", "your best picture yet. everything you learned in one image. take two shifts if you need to."),
]


def lesson_state(state: dict) -> tuple[int, int]:
    return state.get("art_level", 0), state.get("art_lesson_since", 0)


def check_lesson(state: dict) -> str:
    """Advance if an artwork (or room) made during this lesson scored 7+."""
    if "art_level" not in state:          # first shift of art school: only new work counts
        state["art_level"], state["art_lesson_since"] = 0, state.get("shift", 0)
        return ""
    lvl, since = lesson_state(state)
    if lvl >= len(LESSONS):
        return ""
    scores = X._load("memory/room_scores.json", {})
    passed = [p for p, v in scores.items() if v.get("shift", 0) > since and v.get("score", 0) >= 7
              and Path(p).name.startswith("art-")]
    if passed:
        state["art_level"] = lvl + 1
        state["art_lesson_since"] = state.get("shift", 0)
        return f"passed art lesson {lvl + 1} ({LESSONS[lvl][0]}) with {passed[0]}"
    return ""


def lesson_text(state: dict) -> str:
    lvl, since = lesson_state(state)
    done = ", ".join(n for n, _ in LESSONS[:lvl]) or "none yet"
    if lvl >= len(LESSONS):
        return f"You finished art school (all {len(LESSONS)} lessons). Keep pushing: you set your own lessons now."
    name, task = LESSONS[lvl]
    return (f"Art level {lvl}/{len(LESSONS)}. Lessons passed: {done}.\n"
            f"CURRENT LESSON {lvl + 1}: **{name}**: {task}\n"
            "Practise it in your next artworks and in your blueprint schematics. You pass when the art director scores an "
            "artwork made during this lesson 7/10 or higher. Your art is supposed to get visibly better over time.")


# =============================================================================
# Publishing
# =============================================================================
SYSTEM_PAGES = ("site/armory.html", "site/containment.html")
ARCHIVE = "site/archive/"   # the sealed test trials: nobody edits it, not even the janitor


def publish(state: dict) -> None:
    X._dump("site/data/forge.json", list(reversed(forge_items())))
    X._dump("site/data/containment.json", ward())
    X._dump("site/data/art_school.json", {
        "level": state.get("art_level", 0), "total": len(LESSONS),
        "lessons": [{"name": n, "task": t, "passed": i < state.get("art_level", 0)} for i, (n, t) in enumerate(LESSONS)],
    })
