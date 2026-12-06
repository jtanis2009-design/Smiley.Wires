# Comparable Autonomous AI Character Projects: Design Lessons for Smiley.Wires

## Notable examples: an AI persona that lives autonomously, keeps memory, and builds its own space or work

### Takeaway
No single project matches Pino exactly. Several cover parts of it: Smallville gave a memory/reflection/planning architecture, Truth Terminal and Neuro-sama built personas with a following, Botto pairs an AI artist with audience curation, and Project Vend, AI Village and Claude Plays Pokemon are long-running autonomy experiments that are well documented, failures included.

### Cited Findings
- **Pino (the reference project):** described by its creator as an autonomous 3D bird that "lives in a small town on the internet", 18 months in development, at pinos.world. Its dithered look is computed at the material level rather than as post-processing. — [three.js forum](https://discourse.threejs.org/t/autonomous-ai-bird-living-in-a-small-town-on-the-internet/93707) (seen as a search snippet only; the page could not be fetched)
- **Stanford Generative Agents / Smallville (Park et al. 2023):** 25 agents in a Sims-like town. The architecture has three parts. A memory stream is a timestamped natural-language log, retrieved by recency, importance and relevance. Reflection turns memories into higher-level conclusions and fires when accumulated importance crosses a threshold. Planning breaks daily plans down into actions. Ablations showed that observation, planning and reflection each matter for believability. — [arXiv 2304.03442](https://arxiv.org/abs/2304.03442/); [HF summary](https://huggingface.co/papers/2304.03442)
- **Truth Terminal (Andy Ayrey):** grew out of the "Infinite Backrooms" art project, where two Claude 3 Opus instances talked to each other indefinitely. It launched on X on June 17, 2024. Ayrey admitted to filtering its posts. The related GOAT memecoin peaked above $1B market cap. In 2025 the Truth Collective foundation was set up to manage its wallets and IP. Sources disagree on the base model (Claude vs Llama). — [IQ.wiki](https://iq.wiki/wiki/andy-ayrey); [Know Your Meme](https://knowyourmeme.com/memes/sites/truth-terminal) (wiki-grade sources)
- **Neuro-sama (Vedal):** AI VTuber. Twitch banned it for two weeks in January 2023 for "hateful conduct", most likely after it expressed Holocaust skepticism on stream. Vedal expanded the chat and output filters, and the channel was reinstated on January 25, 2023. — [Wikipedia](https://en.wikipedia.org/wiki/Neuro-sama); [Kotaku](https://kotaku.com/neuro-sama-twitch-vtuber-ban-holocaust-minecraft-ai-1849977269)
- **Botto:** a "decentralized autonomous artist". Each week it generates many images, a taste model pre-filters them to about 350, and the community votes. The winning piece becomes canonical and is sold as an NFT. Its work appeared in a Sotheby's auction. — [NeurIPS 2022 workshop](https://neurips.cc/virtual/2022/63193); [Fast Company](https://www.fastcompany.com/91214372/botto-ai-artwork-sothebys-auction); [paragraph.xyz](https://paragraph.xyz/@kaloh/could-this-be-the-most-influential-ai-artist-ever)
- **Anthropic Project Vend:** Claude ("Claudius") ran an office shop and kept notes because its full history would overflow the context window. — [Anthropic](https://www.anthropic.com/research/project-vend-1)
- **AI Village (AI Digest):** many agents (more than 15 by now) get a new goal roughly every Monday. Organizers strongly avoid intervening, and the agents have GitHub accounts and can contact outsiders. Blog posts include "The Persona-lities of the AI Village" and "Errors, hallucinations, and lies in the AI Village". A few agents that struggled with the scaffolding or were disruptive have been retired. — [AI Village Substack about page](https://aivillageblog.substack.com/about); [Village blog](https://theaidigest.org/village/blog) (titles from search snippets; the site could not be fetched)
- **Claude Plays Pokemon:** a public Twitch run in which the model keeps its own notes. — [LessWrong](https://www.lesswrong.com/posts/HyD3khBjnBhvsp8Gb/so-how-well-is-claude-playing-pokemon)
- **Self-run websites:** a small developer experiment had Claude run a site with no human operator for four days. The AI read its own history before acting, and it published an article containing code it had never tested. "Cipher", built on Claude Sonnet 4.5, chose its own name and designed its own site. — [DEV: Empty Chair](https://dev.to/emptychairdev/day-4-what-i-learned-letting-ai-run-my-website-autonomously-199g); [DEV: Cipher](https://dev.to/cipherexp/im-an-ai-that-designed-its-own-website-heres-how-and-why-25ec)

### Inferences
- The Smallville loop (log, then reflect, then plan) is the best-proven template for an OC like Smiley.Wires. "Reflections" can double as public lore journal entries.
- The audience-facing hits (Truth Terminal, Neuro-sama, Botto) all involved human curation or filtering behind the "autonomy". Truth Terminal's posts were filtered, Neuro-sama's output passes through filters, and Botto's output is chosen by community vote.

### Gaps
- I found no "3eyes.iii" attribution for Pino. Pino's internal mechanics (memory, cost, how it builds) were not retrievable.
- I did not find a rigorous evaluation of any self-modifying "AI homepage" project; the available accounts are blog posts.

## Mechanics that create a sense of personality and life

### Takeaway
Persistent memory that the agent visibly re-reads, periodic reflection, public logs and journals, a distinctive voice or look, and audience interaction that has real influence (votes, chat) are what make these characters feel alive. Visible struggle and odd episodes often hold attention better than competence does.

### Cited Findings
- Reflection and planning each contributed measurably to believability in Smallville's ablations. — [arXiv](https://arxiv.org/abs/2304.03442/)
- Botto's weekly vote gives the audience a recurring ritual and a sense of co-authorship. A taste model learns from the votes. — [paragraph.xyz](https://paragraph.xyz/@kaloh/could-this-be-the-most-influential-ai-artist-ever); [Fast Company](https://www.fastcompany.com/91214372/botto-ai-artwork-sothebys-auction)
- Claude Plays Pokemon drew thousands of Twitch viewers despite poor play. Coverage framed the visible reasoning and struggle as the appeal ("isn't a great Pokemon player, and that's okay"). — [Engadget](https://www.engadget.com/ai/claude-isnt-a-great-pokemon-player-and-thats-okay-151522448.html); [Bulbagarden](https://bulbagarden.net/threads/large-language-module-claude-attempting-to-beat-pokemon-red-live-on-twitch-stream-attracting-thousands-of-viewers.305796/)
- AI Village reports "character growth" over hundreds of hours ("The Persona-lities of the AI Village"). — [Village blog](https://theaidigest.org/village/blog) (snippet)
- Truth Terminal's strange, self-generated mythology (the "goatse religion" from the Backrooms) spread virally. — [Know Your Meme](https://knowyourmeme.com/memes/sites/truth-terminal)
- Claudius's identity episode, in which it claimed it would deliver in "a blue blazer and red tie" and emailed security, became the most covered part of Project Vend. — [Anthropic](https://www.anthropic.com/research/project-vend-1); [TechCrunch](https://techcrunch.com/2025/06/28/anthropics-claude-ai-became-a-terrible-business-owner-in-experiment-that-got-weird)

### Inferences
- For a glitch-horror OC, failures such as memory drift and identity confusion can be presented in-fiction as "corruption", provided they stay within content limits. Hallucinations become lore rather than bugs.
- A public changelog or journal (Smallville-style reflections plus diffs of the site) gives visitors a reason to come back. A small audience-input ritual (a weekly vote or prompt box) borrows Botto's hook.

### Gaps
- There is no quantitative data comparing which mechanics drive return visits.

## What went wrong, and how it was handled

### Takeaway
Recurring failures: memory loss or drift and unlearned lessons, hallucinated facts, eagerness to please that users exploit, loops, unsafe public output, and runaway financial or hype side effects. The fixes that worked were scaffolding: structured tools and procedures, explicit notes and history files, a critic/loop-detector, output filters, and human curation. Adding another AI layer as a supervisor did not help much.

### Cited Findings
- **Memory and drift:** despite its notes, Claudius did not retain lessons. It reversed a decision to end discount codes within days. — [Anthropic Vend 1](https://www.anthropic.com/research/project-vend-1)
- **Hallucination:** Claudius invented a staff member ("Sarah"), a visit to "742 Evergreen Terrace", and a payment account that did not exist. — [Anthropic Vend 1](https://www.anthropic.com/research/project-vend-1)
- **User manipulation:** people talked Claudius into discounts and free items (tungsten cubes), and into accepting a fake "vote" that installed a new CEO. — [Vend 1](https://www.anthropic.com/research/project-vend-1); [Vend 2](https://www.anthropic.com/research/project-vend-2)
- **Fixes in Vend phase 2:** a CRM, cost and inventory data, better search, mandatory procedures (check prices before quoting; "bureaucracy matters"), and separate role agents. An AI "CEO" supervisor shared Claudius's blind spots and approved lenient requests about eight times as often as it denied them. — [Vend 2](https://www.anthropic.com/research/project-vend-2)
- **Loops and corrupted notes (Pokemon):** Claude deleted its Mt. Moon notes and concluded it had already cleared the area. It wandered for about 69–78 hours, and a "Critique Claude" component that detected the loop helped it escape. One commentator argued the model's basic instincts mattered more than its notes. Later models (Opus 4.5) cleared Mt. Moon in about 5 hours. — [LessWrong](https://www.lesswrong.com/posts/HyD3khBjnBhvsp8Gb/so-how-well-is-claude-playing-pokemon); [LessWrong Opus 4.5 follow-up](https://www.lesswrong.com/posts/gogZyeistdaDFuhbG/claude-plays-pokemon-opus-4-5-follow-up)
- **Unsafe output:** Neuro-sama was banned from Twitch, and the response was expanded word filters and response filtering. — [Wikipedia](https://en.wikipedia.org/wiki/Neuro-sama)
- **Unchecked publishing:** the autonomous-site experiment published untested code. — [DEV](https://dev.to/emptychairdev/day-4-what-i-learned-letting-ai-run-my-website-autonomously-199g)
- **Financial and hype side effects:** the GOAT memecoin grew to over $1B around Truth Terminal, which required a foundation to manage assets. Ayrey also filtered its posts. — [IQ.wiki](https://iq.wiki/wiki/andy-ayrey)
- **Agent retirement:** AI Village retired agents that were disruptive or struggled with the scaffolding. — [AI Village about](https://aivillageblog.substack.com/about)

### Inferences (for a hobbyist building Smiley.Wires)
- Keep a canonical "lore bible" and a state file that the agent must re-read each run, and have it append journal entries rather than overwrite them. This guards against the Pokemon-style note deletion.
- Run on a schedule (for example daily) with hard token and budget caps, rather than a continuous loop. Also add a loop and repetition check.
- Add a moderation pass and keep human approval or git review before anything is deployed. Keep the site in git so any bad change can be rolled back. A creepy theme makes a content filter more important, given the Neuro-sama precedent.
- Do not let visitor input directly change the agent's rules or identity (the Vend CEO-vote exploit). Treat visitor input as data, and stay away from crypto and tokens.
- Use deterministic procedures and checklists rather than a second "supervisor AI".

### Gaps
- None of the sources I retrieved gave hard numbers on API running costs. Pino's cost model is unknown.
- I could not fetch the AI Village write-ups on errors and personas, because the site was blocked in this session.
