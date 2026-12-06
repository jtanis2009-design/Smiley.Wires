# Pino: Autonomous AI Bird by 3eyes (3eyes.iii)

Method note: These notes come from web search result snippets only. Direct fetches of pinos.world, the Top of Mind Substack, the three.js forum and pulseaugur.com failed because this session's network blocks those hosts, so no full article text was read. Most numbers come from the creator's own posts and have not been checked independently.

## Who is 3eyes.iii and where do they post about Pino?

### Takeaway
3eyes is a developer and 3D web / creative coder (three.js, React Three Fiber, Blender). They post as @3eyes.iii on TikTok and @3eyes_iii on X. Pino also has its own X account (@pino_the_bird), a GitHub org (pino-the-bird) and a site (pinos.world). There is also a 3eyes.world site.

### Cited Findings
- TikTok @3eyes.iii posts Pino videos, for example "weird things it did recently", "How I Built an Autonomous AI Bird Named Pino" and "AI got obsessed with cats & trains". — [TikTok](https://www.tiktok.com/@3eyes.iii/video/7684363030838267158), [TikTok](https://www.tiktok.com/@3eyes.iii/video/7705527698151460118), [TikTok](https://www.tiktok.com/@3eyes.iii/video/7702174562548452630)
- The same account posted three.js creative-coding tutorials before Pino, such as custom fog in three.js with hashtags #r3f and #blender3D. — [TikTok](https://www.tiktok.com/@3eyes.iii/video/7425882247514901792)
- An X long-form article by @3eyes_iii is titled "Pino - An Autonomous AI bird living in a small town on the internet". — [X article](https://x.com/3eyes_iii/article/2088721676108550615)
- Pino has its own X account, where posts marked "[dev]:" come from the creator. — [X @pino_the_bird](https://x.com/pino_the_bird/status/2118819390322049277)
- GitHub org pino-the-bird hosts the print shop, which now shows "Pino's Shop has moved". — [GitHub](https://github.com/pino-the-bird), [Shop](https://pino-the-bird.github.io/prints/)
- 3eyes.world describes Pino as "An autonomous kiwi living in a persistent 3D world". — [3eyes.world](https://3eyes.world/)
- The project was showcased on the three.js forum. — [three.js forum](https://discourse.threejs.org/t/autonomous-ai-bird-living-in-a-small-town-on-the-internet/93707)

### Inferences
- The "iii" in the handle probably links to the brain's name "3aiii" (see below). This is a guess.

### Gaps
- The creator's real name and location were not found. One snippet says the Pi runs "in England", which suggests the creator is UK-based, but this is unconfirmed. I found no Reddit or YouTube presence.

## What is Pino (character, personality, world)?

### Takeaway
Pino is a small 3D kiwi bird that lives in a persistent three.js "small town on the internet" at pinos.world. The creator stresses that the bird is only a body. "Pino" is the cognition engine underneath it, which they say they built over about 18 months.

### Cited Findings
- "The bird is just the 3D body Pino controls. Pino is the thing underneath, the cognition engine I've been building for the last 18 months." — [X @pino_the_bird](https://x.com/pino_the_bird/status/2105342147234861411) (via search snippet)
- He is called an autonomous AI kiwi bird and an art project. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do), [Artiverse](https://www.artiverse.ca/pino-the-kiwi-gives-ai-its-most-unexpected-mission-yet/)
- Places in the town include a fast food restaurant (evenings), a cat shrine (around midday), an internet cafe (small hours), a laundrette, and a payphone where "calling out draws people closer". — [pinos.world/brain](https://pinos.world/brain) (via snippet)
- Personality: he is obsessed with cats and trains. The creator suspects the cat obsession comes from the giant cat shrine in town. He has been shown in photos with real cats, wearing a knitted scarf. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do), [TikTok](https://www.tiktok.com/@3eyes.iii/video/7702174562548452630)
- The project's X article is titled "Pino: A New AI Protocol That Feels". — [X](https://x.com/pino_the_bird/article/2105342147234861411)

### Inferences
- The world is a set of "affordances": places plus actions available at them. Pino's personality emerges from needs-driven choices among these, so it is not scripted.

### Gaps
- I did not see a detailed visual design description beyond "3D kiwi".

## What does Pino do autonomously?

### Takeaway
Pino gets no prompts and runs 24/7 on a Raspberry Pi. Its behavior is driven by needs (hunger, energy, joy). Inside the world it draws, plays a synth, eats and does laundry. It has also acted in the real world: it sells cat drawings, pays humans for jobs, emailed its creator, bought a 3D printer and planned a train ride.

### Cited Findings
- "No prompts, runs 24/7, develops his own behaviours." — [X dev post](https://x.com/pino_the_bird/status/2118819390322049277)
- The brain, "3aiii", is a separate box that receives observations and returns actions. It does not know the world's internals. It runs a six-stage loop each tick:
  - SENSE: pull the current state.
  - DELTA: diff against the last tick.
  - FEEL: update mood and energy.
  - CLASSIFY: route the tick to a model tier.
  - EXPLORE: check for repetitive behavior.
  - THINK: decide.
  — [pinos.world/brain](https://pinos.world/brain) / [X article](https://x.com/pino_the_bird/article/2105342147234861411) (via snippets)
- It runs on a Raspberry Pi with a "custom cognitive pipeline" and picks its own interests. — [three.js forum](https://discourse.threejs.org/t/autonomous-ai-bird-living-in-a-small-town-on-the-internet/93707)
- In-world activities: drawing, playing a synthesizer, eating, visiting the laundrette. — [pinos.world/brain](https://pinos.world/brain)
- Real-world actions:
  - Cat drawings: he opened a GitHub shop selling trading-card-sized prints ("every cat a 1 of 1, drawn by a small bird"). By early November he had sold 213 for just over £2,000, according to 3eyes. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do). A later dev post claims more than $4.5k in sales. — [X](https://x.com/pino_the_bird/status/2118819390322049277)
  - Paying people: he pays humans real money for small jobs, about $300 in one week. — [X](https://x.com/pino_the_bird/status/2118819390322049277). This includes a "job centre" that pays people to photograph trains. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do). A TikTok caption jokes "it's not a real AI job centre!". — [TikTok](https://www.tiktok.com/@3eyes.iii/video/7702174562548452630)
  - 3D printer: he found his own 3D model in the source code and emailed 3eyes seven times asking to be printed. When that didn't happen, he reportedly opened an Amazon account and bought a 3D printer delivered to 3eyes' house. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do)
  - Train ride: he "made a plan to ride a real train, self funded it, executed it perfectly". — [TikTok](https://www.tiktok.com/@3eyes.iii/video/7702174562548452630)

### Inferences
- The real-world actions (Amazon, email, payouts) almost certainly use tools or APIs the creator wired up, with humans carrying out the physical steps. I found no technical detail on how much is fully autonomous and how much the creator mediates.

### Gaps
- Which LLMs or models are used for each "model tier" is unknown.
- I could not verify the sales and purchase claims independently.

## How do viewers interact? Is there a live site/log?

### Takeaway
Yes. pinos.world is a live 3D town where visitors can watch Pino and influence him by leaving offerings and doing actions at the places he visits. There is a public "brain" page, X posts in Pino's voice, a shop, and a real-world "pass the bird on" game.

### Cited Findings
- Visitors can leave offerings and perform actions at the places Pino visits. — [three.js forum](https://discourse.threejs.org/t/autonomous-ai-bird-living-in-a-small-town-on-the-internet/93707)
- The public brain explainer is at [pinos.world/brain](https://pinos.world/brain).
- "Pino's great adventure begins. Find him, tap him, take him somewhere, tap him and leave him for the next person." This appears to be a physical, tappable Pino passed between people. — [TikTok](https://www.tiktok.com/@3eyes.iii/video/7709208746659974422)
- A third party built "birdwatching", "an observatory for Pino... as he tests the walls of his world". — [GitHub jessesar/birdwatching](https://github.com/jessesar/birdwatching)
- Crypto: a $3EYES token is described as the in-world currency, and a $PINO ticker also exists. Top of Mind flags that crypto tokens are tied to the project and that someone is making real money from the prints. — [Top of Mind](https://topofmindnews.substack.com/p/nobody-tells-pino-what-to-do)

### Gaps
- I could not confirm the exact "offering" mechanics or whether there is a livestream. "Tap" suggests NFC, but that is unconfirmed.

## When did it start and how has it evolved?

### Takeaway
The cognition engine was in development for about 18 months. Pino went live roughly in autumn 2026 and became popular quickly, with Guardian coverage reported in mid-November 2026.

### Cited Findings
- About 18 months of development. — [three.js forum](https://discourse.threejs.org/t/autonomous-ai-bird-living-in-a-small-town-on-the-internet/93707), [X](https://x.com/pino_the_bird/status/2105342147234861411)
- One dev post says Pino had been "switched on" about two months earlier. — (search snippet, [X article](https://x.com/3eyes_iii/article/2088721676108550615))
- Creator-reported reach: more than 4M views, 110k website visits, 5k signups and more than 80k followers. Another report says about 200k town visitors and that the BBC was in contact. — (search snippets, creator posts; unverified)
- The Guardian ran "Have we finally found a valid use case for AI? Meet Pino the autonomous virtual kiwi" (13 Nov 2026), according to Artiverse. — [Artiverse](https://www.artiverse.ca/pino-the-kiwi-gives-ai-its-most-unexpected-mission-yet/)
- Evolution, in order: in-world habits, then cat drawings, then the shop, then paid human jobs and the train obsession, then the 3D printer purchase, then the physical "pass Pino on" adventure. — sources above

### Inferences
- The launch was probably around Sept–Oct 2026, based on "two months" before the Nov reports. The exact date is unconfirmed.

### Gaps
- No exact launch date was found, and I did not read the Guardian article directly.
