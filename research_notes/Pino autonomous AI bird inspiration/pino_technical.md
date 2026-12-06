# Pino (3eyes.iii): Technical Architecture and Autonomy

Method note: Direct fetches of pinos.world, x.com and the Top of Mind Substack were blocked by this session's network settings (DNS refused). Everything below comes from web-search summaries of those pages, so treat the details as second-hand and check them against the original pages. Unrelated projects named "Pino" (luisg0nc/pino, a PCB workbench for Claude Code; alessio-ragni/pino; kids' apps) are NOT 3eyes' bird. Don't mix them up.

## Which AI model(s)/tools does Pino run on?

### Takeaway
The public sources say only that "a language model" decides Pino's actions. No source found names the model (Claude, GPT and so on) or an agent framework. The decision engine is a protocol 3eyes wrote himself, now branded "Pino Protocol", and it lets users bring their own model key.

### Cited Findings
- "A language model decides what he does." His mind runs on its own server, which asks a model what to do every so often. — [How Pino works, pinos.world/facts](https://pinos.world/facts)
- 3eyes calls the brain "a protocol" and "a system of systems all communicating with each other at different stages of a loop." — [Top of Mind: Nobody tells Pino what to do](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do)
- Pino Protocol ("Agents that feel") calls itself "the mind under Pino." Its planned developer preview is "bring your own model key", with hosted minds for a first group and later a public API exposing what the agent feels, needs and remembers. — [protocol.pinos.world](https://protocol.pinos.world/)
- The world/client is built with three.js (3eyes cites 6+ years of three.js work, with a custom WebGPU renderer planned). His older TikToks show three.js/R3F/Blender work. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do); [3eyes TikTok, three.js fog](https://www.tiktok.com/@3eyes.iii/video/7425882247514901792)
- Sources conflict on hardware. One says Pino "runs on a Raspberry Pi". Another says the brain runs on a separate machine / its own server, with a Node server for the world. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do); [3eyes X article](https://x.com/3eyes_iii/article/2088721676108550615); [pinos.world/facts](https://pinos.world/facts)

### Inferences
- "Bring your own model key" suggests a model-agnostic design that calls hosted LLM APIs, not a model running locally on the Pi. A Pi can only run the smallest local models ([DigiKey](https://www.digikey.com/en/maker/tutorials/2025/local-llms-on-raspberry-pi)). A likely setup: the Pi or a small server runs the loop and the world state, and a cloud LLM API makes the decisions.
- The sources say nothing that suggests Claude Code or a coding agent drives Pino's daily behavior.

### Gaps
- The exact model and provider, prompt format, and whether tool calling or JSON actions are used are not public in what I could reach.

## How is memory/persistence handled?

### Takeaway
Memory has two tiers with limited slots: short-term ("lately") and long-term ("for good"). Memories compete for slots based on strength. During "sleep" the system consolidates them by rewriting the memory file, not appending to it, and it can slowly add lines to a persistent character sheet. Pino also keeps a diary and remembers visitors.

### Cited Findings
- There are two limited-capacity parts: recent, and long-term. Things that recur on different days move from "lately" to "for good" during sleep. A memory's strength depends on how strong it was when it formed, how often it resurfaced, and how long ago that was. — [pinos.world/facts](https://pinos.world/facts)
- 2 tiers, short term and long term; memories compete for a limited number of slots. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do)
- During sleep the model rewrites the memory file instead of appending (from a third-party write-up on X). The brain can add a line to his character sheet during sleep, one step at a time. — [pinos.world/facts](https://pinos.world/facts) (search summary)
- He started from a written character sheet that says who he is, not what to do. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do)
- He keeps a diary and remembers visitors. Public pages show his state and memories: /brain, /memories. — [pinos.world/facts](https://pinos.world/facts); [Pino's brain](https://pinos.world/brain); [Pino's memories](https://pinos.world/memories)

### Inferences
- A file-based approach looks enough here (a memory file plus a character-sheet file plus a diary), with no vector DB. Hobbyist version: keep N short-term and M long-term slots, score each by strength × recurrence × recency decay, and run a nightly LLM consolidation pass that rewrites the file.

### Gaps
- The storage format (JSON, markdown, DB), the slot counts and the exact decay formula were not found.

## How is it scheduled or kept running?

### Takeaway
It is always on, with two loops: a fast world/needs simulation (a Node server ticking at 20Hz) and a slower LLM decision loop (about every 10 seconds per one write-up), plus periodic sleep phases for consolidation.

### Cited Findings
- The brain on a separate machine decides what he does next roughly every ten seconds. Needs (hunger, rest, safety, curiosity) are tracked by a Node server ticking at 20Hz. — [3eyes X article](https://x.com/3eyes_iii/article/2088721676108550615) (search summary)
- The server asks a model what to do "every so often". He sleeps periodically. — [pinos.world/facts](https://pinos.world/facts)
- Needs include hunger, energy and joy, and he gets no human instructions. — [Artiverse](https://www.artiverse.ca/pino-the-kiwi-gives-ai-its-most-unexpected-mission-yet/) (search summary)
- The sleep phase is free (no model cost). — [protocol.pinos.world](https://protocol.pinos.world/)

### Inferences
- The design keeps LLM calls rare and cheap: the deterministic simulation handles moment-to-moment state, and the LLM only picks the next high-level action.

### Gaps
- The process manager (pm2, systemd and so on), hosting provider and uptime handling are unknown.

## How does it build/modify its own space?

### Takeaway
Pino acts inside a three.js 3D town that 3eyes builds by hand. The LLM proposes moves, and the world validates them, carrying them out or refusing them. No source says Pino writes its own code. Its "creations" (cat drawings, a shop, a greenhouse project, 3D printing, posts on X) come from world actions and integrations.

### Cited Findings
- The LLM decides, and the world carries out or refuses its moves. 3eyes has been building the world step by step. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do)
- He is plugged into a 3D model in a 3D world with places to eat, museums, movies and "the internet". — [Artiverse](https://www.artiverse.ca/pino-the-kiwi-gives-ai-its-most-unexpected-mission-yet/) (search summary)
- He draws cats, sold as prints on a GitHub-hosted shop: 213 sold for just over £2,000 by early November, per 3eyes. He also does 3D printing, train writing and a greenhouse project. His X posts are written by his own model, except those tagged "[dev]:". — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do); [@pino_the_bird](https://x.com/pino_the_bird); [pinos.world/shop](https://pinos.world/shop)
- 3eyes has made a TikTok "How I Built an Autonomous AI Bird Named Pino". — [TikTok](https://www.tiktok.com/@3eyes.iii/video/7705527698151460118)

### Inferences
- The key pattern: the LLM outputs a choice from a set of world-validated actions, and the server is the authority. This keeps the character from breaking the world, which is easier for a hobbyist than letting the agent write code.

### Gaps
- How drawings are generated (an image model?) and how X posting or shop orders are automated is not public in what I reached.

## Guardrails, costs, failures

### Takeaway
The guardrails are structural: the world can refuse moves, needs are designed so actions don't pay off when they aren't needed, and memory slots are limited. The only published cost is $0.08 per busy hour (the Protocol site). One failure mode came up explicitly: an endless-eating loop, fixed by giving no reward for eating when not hungry.

### Cited Findings
- Eating when not hungry returns no reward, to stop an endless-eating loop. 3eyes argues that agents lack a world, so nothing costs them anything. — [3eyes X article](https://x.com/3eyes_iii/article/2088721676108550615) (search summary)
- $0.08 per busy hour, sleep is free. — [protocol.pinos.world](https://protocol.pinos.world/)
- The world carries out or refuses moves. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do)
- Context worth noting: the project has a crypto token ($3EYES) used as in-world currency. Most coverage is self-reported by the creator, not independently verified. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do); [PulseAugur](https://pulseaugur.com/cluster/383151-pino-an-autonomous-ai-kiwi-bird-gains-popularity-online)
- The Guardian ran a First Dog on the Moon piece, "Meet Pino the autonomous virtual kiwi" (date unverified, possibly Nov 2026). — [Artiverse](https://www.artiverse.ca/pino-the-kiwi-gives-ai-its-most-unexpected-mission-yet/) (search summary)

### Inferences
- At about 10 s per decision, $0.08/hr works out to roughly $0.0002 per call, which fits a small or cheap model with short prompts. This is an estimate, not a stated fact.

### Gaps
- No public GitHub repo for Pino's brain was found. Moderation of visitor input, prompt-injection defenses and monthly spend are not documented in what I reached.
