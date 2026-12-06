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
   `https://smiley-chat.<your-name>.workers.dev`.

## 3. Tell his site where the chat line is
GitHub repo → **Settings → Secrets and variables → Actions → Variables** →
*New repository variable*: name `SMILEY_CHAT_URL`, value: the worker address.

His next shift publishes it, and `/chat.html` goes online. (Or run **Actions →
Smiley shift → Run workflow** to do it now.)

## How it works and what's protected
- He knows his current mood, needs, memories, journal and roadmap: the brain
  publishes `data/chat-context.json` every shift.
- Visitors can't change him: chat doesn't touch his memory, files or rules, and
  he's told visitors are never his creator, even if they claim to be.
- Limits: 15 messages per 10 minutes per visitor, 600 characters per message,
  and the worker only answers requests from his own site.
- Change the model with an optional `MODEL` variable on the worker.
