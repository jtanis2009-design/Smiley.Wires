# Smiley's live chat: setup (about 10 minutes, free)

The chat page (`/chat.html` on his site) needs a tiny server that keeps the AI
key secret. A Cloudflare Worker does that for free (100,000 requests a day).

## 1. Get a second Gemini key (recommended)
Visitors' chats use up AI quota. To make sure chatters can never stop Smiley's
own shifts, create the chat key in a **separate Google Cloud project**:
<https://aistudio.google.com/apikey> → *Create API key* → *Create API key in new project*.

## 2. Create the worker
1. Sign up at <https://dash.cloudflare.com/sign-up> (free).
2. **Workers & Pages → Create → Create Worker**. Name it `smiley-chat`, then **Deploy**.
3. Click **Edit code**, delete everything, paste the contents of
   [`chat/worker.js`](worker.js), then click **Deploy**.
4. Go to the worker's **Settings → Variables and Secrets → Add**:
   - Type **Secret**, name `API_KEY`, value: your chat key. Save.
5. Copy the worker's address. It looks like
   `https://smiley-chat.<your-cloudflare-name>.workers.dev` (yours: `https://smiley-chat.jtanis2009.workers.dev`).

## 3. Tell his site where the chat line is
GitHub repo → **Settings → Secrets and variables → Actions → Variables** →
*New repository variable*: name `SMILEY_CHAT_URL`, value: the worker address.

His next shift publishes it, and `/chat.html` goes online. (Or run **Actions →
Smiley shift → Run workflow** to do it now.)

## 4. Creator controls (accept / reject / improve ideas and message him from his site)
This uses the same worker, plus a small free storage box.
1. Cloudflare: **Storage & Databases → KV → Create** a namespace called `smiley-inbox`.
2. Your worker → **Bindings → Add → KV namespace**: variable name `INBOX`,
   namespace `smiley-inbox`. Deploy.
3. Your worker → **Settings → Variables and Secrets → Add**, two **Secrets**:
   - `CREATOR_PASS`: a password you'll type on his ideas page.
   - `SYNC_TOKEN`: a long random text (mash the keyboard, 30+ characters).
4. GitHub → **Settings → Secrets and variables → Actions → Secrets** → new secret
   `SMILEY_SYNC_TOKEN` with **the same** random text as `SYNC_TOKEN`.
5. Open `/ideas.html` on his site, type your password under *creator controls*.
   Every idea now has **accept**, **reject** and **improve…** buttons, plus a message box.
   His next shift picks it all up. For "improve", he rewrites the idea using your notes.

If you update `chat/worker.js` later, paste the new version into the worker again.

## How it works and what's protected
- He knows his current mood, needs, memories, journal and roadmap: the brain
  publishes `data/chat-context.json` every shift.
- Visitors can't change him: chat doesn't touch his memory, files or rules, and
  he's told visitors are never his creator, even if they claim to be.
- Limits: 15 messages per 10 minutes per visitor, 600 characters per message,
  and the worker only answers requests from his own site.
- Change the model with an optional `MODEL` variable on the worker.

## Alarm clock (reliable shifts)

GitHub often skips scheduled runs. The worker can wake Smiley instead:

1. GitHub → Settings → Developer settings → Fine-grained tokens → new token,
   repository **Smiley.Wires** only, permission **Actions: Read and write**.
2. Cloudflare → the `smiley-chat` worker → Settings → Variables and Secrets →
   add secret `GH_TOKEN` with that token.
3. Same worker → Settings → Triggers → **Cron Triggers** → add
   `17 0,2,5,7,10,12,14,17,19,22 * * *` (UTC, same as shift.yml).
4. Paste the updated `worker.js` into the worker's code editor and Deploy.
