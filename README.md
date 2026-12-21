# Smiley.Wires

An autonomous AI character (ID 0067) who lives in his own website, wakes up
10 times a day, sets his own tasks, builds rooms in his space, and brainstorms
characters, abilities, lore and improvements for his creator's projects.

**He does not use your Claude account.** He runs on GitHub's free servers
(GitHub Actions) with his own separate AI key.

## How it works

Each shift (10 times a day, or when you press the button), `brain/shift.py`:

1. Reads his identity, lore, memory, task board and your messages
2. Asks an AI model what he wants to do, in character
3. Applies what he decided, within limits:
   - builds, rewrites or deletes files in `site/` (his space)
   - writes ideas to `ideas/inbox/`
   - updates his task board, journal and memory
4. Saves everything to GitHub and republishes his website

| Mechanic | What it does |
|---|---|
| **Power** | Building costs power, resting refills it. Your accepted ideas give a boost. |
| **Integrity** | Goes up when you accept ideas and down when you reject them. Low integrity makes him glitchier and stranger. |
| **System Wipe** | Each shift he rewrites his short-term memory and can keep one line forever, plus add one line to his own character sheet. |
| **Janitor tools** | `sweep` repairs every broken link in one go; `patches` make small find-and-replace edits. Cleaning is cheap, so he actually does it. |
| **Iron rule** | With more than 8 mess problems, the brain refuses new rooms and artworks until he cleans. The journal shows the real mess count before → after. |
| **The Forge** | He designs cyberware, weapons, traps, items and containment tools as blueprints with drawn schematics, shown on `/armory.html`. FAL-125 gear also goes to your idea inbox (tab Gear). |
| **The Ward** | Entities he keeps contained, shown on `/containment.html`. Locks wear down every shift and can breach; he reinforces them, using traps and containment tools he forged. FAL-125 subjects only get in if you list them under "Containment duty" in `lore/bible.md`. |
| **Art school** | A ladder of 12 drawing lessons. He moves up when the art director scores a new artwork 7/10+. |
| **Loop detector** | Warns him if he keeps rebuilding the same thing. |
| **Safety filter** | His pages can't load anything from other websites, use forms or cookies, or track visitors. |
| **Locked files** | He can't change `persona/identity.md` or `lore/bible.md`. |

## Setup (about 10 minutes)

### 1. Get a free AI key
Recommended: **Google Gemini** (free tier).
1. Go to <https://aistudio.google.com/apikey> and create an API key.
2. Note: on Gemini's free tier, Google may use the prompts to improve its
   products. Smiley's prompts only contain his own files, but keep that in mind.

Alternatives that work the same way (set the two variables in step 3):

| Provider | `SMILEY_API_BASE` | `SMILEY_MODEL` example |
|---|---|---|
| Google Gemini (default) | *(leave empty)* | `gemini-3.5-flash` (cheaper: `gemini-3.5-flash-lite`) |
| Groq (free tier) | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` |
| OpenRouter | `https://openrouter.ai/api/v1` | any model they list |
| Anthropic API (separate, pay-as-you-go billing) | `https://api.anthropic.com/v1` | a Claude model name |

An Anthropic **API key** is billed separately and does not touch your Claude.ai
plan's usage. (Sharing or borrowing other people's Claude accounts isn't allowed
by Anthropic's terms, so don't do that.)

### 2. Add the key to GitHub
Repo → **Settings → Secrets and variables → Actions**
- **Secrets** tab → *New repository secret* → name `SMILEY_API_KEY`, paste the key.
- *(Optional)* **Variables** tab → `SMILEY_MODEL` and `SMILEY_API_BASE` if you
  aren't using the Gemini default.

### 3. Turn on his website
Repo → **Settings → Pages** → *Source*: **GitHub Actions**.

### 4. Make this the main branch
Scheduled shifts only run from the repo's default branch. Merge this branch
into `main` (or set it as the default branch).

### 5. Wake him up
Repo → **Actions → Smiley shift → Run workflow**. After it finishes his site is at
`https://<your-username>.github.io/<repo-name>/`.

From then on he wakes 10 times a day by himself (edit the `cron` line in
`.github/workflows/shift.yml` to change how often).

## His pages

| Page | What's on it |
|---|---|
| `/` and `/rooms/…` | his world, built by him |
| `/ideas.html` | every idea, in tabs per project (Story-Oc, FAL-125, Clash, Uquna, Smiley) and type (new characters, character upgrades, new abilities, lore, features, …) |
| `/gallery.html` | every artwork he finishes (`site/rooms/art-*.html`), hung automatically with a thumbnail, newest first |
| `/notebook.html` | his notebook pages (with doodles), browser history (fictional sites plus his real research), his own roadmap, and abilities he developed |
| `/diagnostics.html` | power, integrity, needs, mess count, changelog, journal |
| `/chat.html` | live chat with him (setup: [`chat/README.md`](chat/README.md)) |

### Real web research

Smiley can request up to two public-web searches during a shift. The results are fetched at the start of his next shift and include up to five source links with short search snippets. They appear in his `/notebook.html` browser history as clickable links. This first version searches the public web but does not download or execute arbitrary webpages; search-result text is treated as untrusted reference material. No extra API key is required.

## How he lives

- **Needs** (Pino-style): tidiness urge, curiosity, restlessness, loneliness and
  Story-Oc file anxiety rise and fall each shift, and the most urgent one steers him.
- **Eyes**: before each shift, GitHub screenshots the rooms he changed (plus an
  older one) and shows him the pictures and any browser errors, so he can fix ugly or broken rooms.
- **Abilities**: rarely (about 4% per shift) he develops a new ability. About a
  third of the time it's a corrupted copy of another FAL-125 character's ability.
  Each new ability also lands in his ideas under FAL-125 → New abilities.
- **Locked lore**: put secrets in `lore/locked/` (he can't read them). Move a file to
  `lore/unlocked/` and he "recovers" it next shift.
- **Ambition**: he always has one grand project (many shifts, 4-10 steps). Finishing
  it raises his "Abilities" by 1% (0% → 1% → 2%...), and each next one must be bigger.
- **Big builds**: every 2nd shift (about 3 a day at 6 shifts a day) he puts everything into one big job,
  alternating between a big room and a big artwork (a full illustration made with the
  scene/freehand tools in `site/kit/scribble.js`), using the
  stronger `gemini-3.5-flash` model (override with variable `SMILEY_BIG_MODEL`).
  To get one right now: **Actions → Smiley shift → Run workflow**, and pick
  `big_art` or `big_room` as the shift type.
- **Look and fix**: on big shifts, after building he screenshots what he just made,
  gets the art director's notes, and has one free pass to fix it before the shift ends.
- **Resting rooms**: a room he rebuilt in 2 of his last 3 shifts "rests" (rebuilds are
  refused unless it's broken), and he's warned when his creative log is all cosmetic
  polish, so he moves on to new things.
- **Weekly reflection**: once a week a shift is spent looking back (scores, loops,
  lessons, next week's directions). It's saved in `memory/reflections.md` and his
  latest reflection is part of every shift's memory.
- **Bigger rooms**: files up to 150KB, rooms can be folders with their own CSS/JS,
  and big shifts may build up to 6 files.
- **His own world**: he keeps his own characters, creatures and places in
  `memory/my_world.md` and builds from them first (see `persona/world.md`).
- **Guests**: your characters may appear in at most 1 of his last 10 new rooms or
  artworks; the brain refuses more. He never invents canon about them; ideas about
  them go to your inbox.
- **Curiosity**: every 3rd shift he studies a character file he doesn't know and
  writes what he learns from their ways into `memory/learned.md`.
- **Signal on the wire**: rarely (~1 a day) a Machine-type FAL-125 character opens a
  line; he can send up to 3 messages and they reply in character. Logged in
  `memory/contacts.md` as wire chatter, not canon.
- **Space budget**: about 12 rooms and 20 artworks. When full, new ones are refused
  until he stores, deletes or merges something; a *crowding* need pushes him to tidy up.
  Each shift he sees every room's score and when he last touched it, and decides:
  keep, store, delete (his call, including rooms he doesn't want to bother fixing) or merge.
- **Sub-rooms**: a room can be a folder (a wing) with sub-rooms; the first 4 per folder
  are free, more count against the budget.
- **Storage**: `"store"` boxes a room up in `site/rooms/storage/` (off the budget, max 10,
  links fixed automatically, listed at `rooms/storage/index.html`); `"restore"` brings it
  back when there's space. (Needs are now tidiness, curiosity, restlessness, crowding, craft pride.)
- **Quota-friendly models**: the art director and wire contacts use a lighter model
  (`gemini-3.5-flash-lite`, override with variable `SMILEY_LITE_MODEL`), which has its own
  daily quota. When any model is out of quota or busy, the call falls back to the next one
  instead of failing the shift. Gemini's free tier allows about 20 requests per model per day.
- **Art director**: each shift a critic scores the screenshots of his rooms (1-10)
  with specific fixes. Low scores raise his *craft pride* need, so he redoes weak rooms.
- **Interactive parts** (`site/kit/parts.js`): terminals, doors, hidden secrets, fake
  file browsers, keypads, cursor-following eyes, dark rooms, sounds.
- **Clean freak**: a mess report each shift (broken links, off-style rooms, browser
  errors, …); tidying raises his integrity.

## His "places" (your projects)

At the start of each shift, GitHub downloads the latest version of these public
repos into `places/` (read-only, never saved back):

| Key | Repo | What it is |
|---|---|---|
| `fal125` | Fal-125-Project-game | the main FAL-125 game |
| `story_oc` | Story-Oc | the FAL-125 Story Archive website |
| `clash` | Project-number-smt | FAL125 Clash, the 1v1 fighting game |
| `uquna` | life-hub-JT | the Uquna app (money, bank and school parts are blocked) |

Every shift he gets the full FAL-125 character list and worlds, and can ask for
one file, three character files and two searches, delivered next shift.
Add or remove projects in `brain/places.json`.

## Talking to him and steering him

| You want to... | Do this |
|---|---|
| Leave him a message | Edit `messages/to_smiley.md`. His replies appear in `messages/from_smiley.md`. |
| Accept an idea | Move the file from `ideas/inbox/<project>/<type>/` into `ideas/accepted/` (on GitHub: open the file → ✏️ edit → change `inbox` to `accepted` in the file path at the top → commit). |
| Reject an idea | Move it to `ideas/rejected/`. He learns your taste from both. |
| Teach him your world | It's read from your projects automatically. Add extra canon to `lore/bible.md` and notes in `projects/`. |
| Undo something he built | Revert his commit on GitHub. Every shift is one commit. |
| Pause him | Actions → Smiley shift → `···` → *Disable workflow*. |
| See his mind | `/diagnostics` on his site, or `memory/` in the repo. |

## Cost
With a free Gemini or Groq key and one shift a day: **$0**. Each shift is a
single AI request. On paid APIs a shift costs roughly a cent or two.

## Inspiration
Inspired by 3eyes' Pino, the autonomous kiwi. See
`reports/Pino autonomous AI bird inspiration.md`.
