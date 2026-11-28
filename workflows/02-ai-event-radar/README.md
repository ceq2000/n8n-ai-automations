# 02 · AI Event Radar

**Every Friday, find the events worth attending or sponsoring, vet them, and publish a bilingual team calendar after one click of approval in Slack.**

| | |
|---|---|
| **Business problem** | A field-marketing or sales team should be at the right events, but finding them means hours of searching every week, half the listings are stale or unconfirmed, and past events clutter the shared list. |
| **What it automates** | Weekly web research by region and audience, AI extraction and vetting, scoring, de-duplication, pruning of past events, a human approval step, and publishing to a live calendar site. |
| **Stack** | n8n · Tavily search API · Claude (extraction, vetting, EN/ES copy) · Slack (approval) · GitHub (publish) · static site on Vercel |
| **Front end** | [EventRadar](https://github.com/ceq2000/eventradar), the calendar this workflow keeps up to date ([live demo](https://eventradar-three.vercel.app/)) |
| **Time to value** | A few hours of weekly research becomes a two-minute review in Slack. |
| **File** | [`workflow.json`](./workflow.json), 15 nodes plus 3 notes |

## How it works

```mermaid
flowchart LR
    S[Every Friday 3 PM] --> C[Radar Config<br/>profile, regions, categories]
    T[Test Run] --> C
    C --> G[Get current calendar<br/>from GitHub]
    G --> Q[Build one search per<br/>region × category]
    Q --> W[Search the web<br/>Tavily]
    W --> A[Claude: extract & vet<br/>structured JSON, EN + ES]
    A --> M[Merge, dedupe & prune<br/>drop past, out-of-window, low fit]
    M --> X{Anything changed?}
    X -->|yes| P[Slack: Publish or Skip]
    P --> Y{Approved?}
    Y -->|yes| H[Commit data/events.json<br/>to GitHub]
    H --> N[Slack: published + links]
    H -. auto deploy .-> V[(Calendar site)]
```

1. **Configure once.** A single *Radar Config* node holds the company profile the AI scores against, the regions and categories with their search terms, the look-ahead window (45 days) and the minimum fit score.
2. **Read what's already published.** The current `data/events.json` comes from GitHub, so the workflow knows which events the team has already seen.
3. **Research.** One web search per region and category (2 × 3 = 6 searches), with retries. A failed search doesn't stop the run.
4. **Extract and vet with AI.** Claude reads the results and returns structured JSON only: dates, link, cost, a 0-100 fit score, whether the date was verified on the organizer's own page, a review note on what to confirm, and every text field in English and Spanish. The prompt forbids inventing facts and makes the model label inferences.
5. **Merge with rules, not AI.** Plain code drops past events, events outside the window, low-fit events and anything without a link, then de-duplicates against the published calendar by a stable id (name + date).
6. **Human in the loop.** If something changed, Slack posts a digest with **Publish** and **Skip this week** buttons. Nothing goes live without a click. If nobody answers in two days, the run ends.
7. **Publish.** On approval the workflow commits the new calendar file. The site redeploys from the commit, and Slack gets links to the calendar and the exact change.

## Example output

Slack approval message from the test run (fictional events):

```text
Event Radar weekly update
3 new event(s), 1 past event(s) removed, 4 on the calendar.

• Medellín Talent Summit  2026-12-04 · colombia / hr · fit 82
   https://example.org/talent-summit
• Peninsula AI Builders Night  2026-12-08 · bay_area / tech · fit 78
   https://example.org/ai-builders
• Valle Dev Hack Night  2026-12-12 · colombia / tech · fit 72 · ⚠ unverified
   https://example.org/valle-dev

[ Publish ]  [ Skip this week ]
```

In that run the workflow also refreshed one event already on the calendar, removed one that had passed, and correctly dropped an event outside the 45-day window and a vendor expo that scored 35/100.

*(All data is fictional. Search, Claude, Slack and GitHub responses were simulated with pinned data; every logic node ran for real.)*

## Design decisions worth noting

- **AI for reading, code for deciding.** The model extracts and judges fit; the window, threshold, de-duplication and pruning are deterministic code you can audit.
- **Honesty is part of the schema.** `verified` is true only when the organizer's own page shows the date. Unverified events still appear, flagged, with a note saying what to confirm.
- **Bilingual by default.** Each event carries `en` and `es` copy with the same facts, so a team in Colombia and the US reads the same calendar.
- **Git as the database.** The calendar is one JSON file in a repo: every weekly change is a reviewable commit, and rolling back is `git revert`.
- **Cost control.** Six searches and six model calls per week, batched two at a time with a short delay.

## Setup (about 20 minutes)

1. **Deploy the calendar.** Fork [EventRadar](https://github.com/ceq2000/eventradar) and deploy it to Vercel (or any static host). It ships with demo data.
2. **Import.** In n8n, go to *Workflows → Import from File* and choose [`workflow.json`](./workflow.json).
3. **Edit Radar Config:** your GitHub owner and repo, Slack channel, site URL, time zone, company profile, regions and categories.
4. **Add credentials** (none ship with this file):

   | Node | Credential type | What to enter |
   |---|---|---|
   | Search the Web | Custom Auth (templated) | header `Authorization: Bearer <your Tavily API key>` |
   | Claude Model | Anthropic | Anthropic API key |
   | Get Current Calendar, Publish Calendar to GitHub | GitHub API | fine-grained token with *Contents: read and write* on your fork only |
   | Ask Team to Approve, Announce Update | Slack API | bot token with `chat:write`; invite the bot to the channel |

5. **Test.** Click *Execute workflow* on **Test Run**. You can pin [`sample-search-result.json`](./sample-search-result.json) on *Search the Web* to try it without a search key.
6. **Go live.** Publish the workflow. It runs every Friday at 3 PM in the configured time zone.

## Swap the parts

| Instead of | Use | Change |
|---|---|---|
| Tavily | SerpAPI, Brave Search, Perplexity, Firecrawl | swap the HTTP Request node; keep `results[].title/url/content` |
| Slack approval | Microsoft Teams, email, n8n Form | swap the send-and-wait node |
| GitHub file | Supabase, Airtable, Notion, Google Sheets | swap the get and publish nodes; the site reads JSON from wherever you point it |
| Claude | OpenAI, Gemini | swap the model sub-node; the prompt and schema stay |
| Events | Webinars, trade shows, grant deadlines, RFPs | change the categories, search terms and company profile |
