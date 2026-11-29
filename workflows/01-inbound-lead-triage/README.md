# 01 · AI Inbound Lead Triage

**Enrich, score and route every inbound lead in seconds, with an AI scoring step that explains itself.**

| | |
|---|---|
| **Business problem** | Demo-request and contact-form leads sit in an inbox for hours. Reps waste time on bad-fit leads and hot ones go cold. |
| **What it automates** | Intake, qualification, enrichment, AI fit scoring, routing to the right channel, CRM update, and an audit log. |
| **Stack** | n8n · Apollo.io (enrichment) · Claude (scoring) · Slack · HubSpot · n8n Data Tables |
| **Time to value** | Lead to rep notification in under 10 seconds instead of hours. |
| **File** | [`workflow.json`](./workflow.json), 19 nodes |

[![The workflow in the n8n editor](./media/canvas.png)](./media/demo.mp4)

▶ [Watch the 35-second walkthrough](./media/demo.mp4) (silent, with captions).

## How it works

```mermaid
flowchart LR
    A[Web form / any POST] -->|webhook| B[Normalize lead]
    T[Manual test<br/>sample lead] --> B
    B --> C{Business email?}
    C -->|no: free or invalid| D[Mark disqualified<br/>no credits spent]
    C -->|yes| E[Apollo people match<br/>title, seniority, size, industry, geo]
    E --> F[Claude ICP scoring<br/>structured JSON + reasoning]
    F --> G[Tier from score<br/>hot ≥75 · warm ≥45 · cold]
    G --> H{Route by tier}
    H -->|hot| I[Slack alert to #hot-leads]
    I --> J[HubSpot contact upsert]
    H -->|warm| J
    H -->|cold| L
    J --> K[Mark CRM sync result]
    K --> L[(Data table<br/>inbound_leads)]
    D --> L
```

1. **Intake.** A webhook accepts any JSON lead (`email`, `first_name`, `last_name`, `company`, `message`, `source`) and answers the form right away, so the visitor never waits on the AI.
2. **Qualify before you pay.** Personal and malformed emails are filtered out *before* enrichment, so no Apollo credits are spent on `@gmail.com` sign-ups.
3. **Enrich.** Apollo's People Match fills in title, seniority, department, LinkedIn, company size, industry, revenue and country. If Apollo is down or has no match, the workflow keeps going and scores on what it knows.
4. **Score with AI.** Claude scores fit 0 to 100 against a written ICP and rubric (company fit 40, persona fit 40, intent 20). A JSON schema forces structured output with sub-scores, a persona label, one-line reasoning and a suggested next step for the rep.
5. **Route.** The tier comes from the score in a plain expression, not from the model, so routing is deterministic and auditable. Hot leads get a Slack alert and go into HubSpot. Warm leads go into HubSpot. Cold leads are only logged.
6. **Log everything.** Every lead, including disqualified ones, gets one row in an n8n Data Table with the score, tier, reasoning and whether the CRM sync worked. That's your reporting and QA trail.

## Example output

Slack alert for the bundled sample lead:

```text
🔥 Hot inbound lead (91/100)
Maria Lopez, VP of Revenue Operations at AcmeCloud (420 employees, computer software, United States)
> We are scaling our SDR team from 6 to 20 reps and need to automate lead routing and enrichment before Q1.
Why: VP RevOps at a 420-person US SaaS company with a time-bound SDR scaling need.
Next step: Book a discovery call within 24 hours and lead with SDR routing.
```

Row written to the `inbound_leads` table:

| email | company | title | employees | score | tier | persona | crm_synced |
|---|---|---|---|---|---|---|---|
| maria.lopez@acmecloud.io | AcmeCloud | VP of Revenue Operations | 420 | 91 | hot | RevOps leader | true |

*(Sample data is fictional. Apollo, Slack and HubSpot responses were simulated in the test run; every logic node and the data table write ran for real.)*

## Design decisions worth noting

- **AI where judgment is needed, code where rules are enough.** The email filter and the tier thresholds are plain rules. Only the fuzzy part (does this person and company fit, and how urgent is the message) goes to the model.
- **Explainable scores.** The rubric splits the score into three sub-scores and asks for a reason, so a sales manager can see *why* a lead was hot and tune the ICP.
- **Few-shot anchors.** Two worked examples in the system prompt keep scores consistent from run to run.
- **Fails soft.** Apollo, Slack and HubSpot steps use retry or continue-on-error, so one flaky API never drops a lead. The log row records whether the CRM sync actually worked.
- **Cost control.** Enrichment only runs on business emails, and the model call is capped at 1,024 output tokens.

## Setup (about 15 minutes)

1. **Import.** In n8n, go to *Workflows → Import from File* and choose [`workflow.json`](./workflow.json).
2. **Create the log table.** Under *Data tables*, create `inbound_leads` with these columns: `email`, `first_name`, `last_name`, `company`, `domain`, `title`, `seniority`, `industry`, `country`, `tier`, `persona`, `reasoning`, `next_action`, `source`, `received_at` (string); `employees`, `score` (number); `crm_synced` (boolean).
3. **Add credentials** (none ship with this file):

   | Node | Credential type | What to enter |
   |---|---|---|
   | Apollo People Match | Custom Auth (templated) | header `X-Api-Key: <your Apollo API key>` |
   | Claude Model | Anthropic | Anthropic API key |
   | Alert Sales in Slack | Slack API | bot token with `chat:write`; invite the bot to `#hot-leads` |
   | Upsert Contact in HubSpot | HubSpot App Token | private app token with `crm.objects.contacts.write` |

4. **Tune the ICP.** Open **AI ICP Scoring** and edit the ICP, rubric and two examples in the system message.
5. **Test.** Click *Execute workflow* on **Test With Sample Lead**.
6. **Go live.** Publish the workflow and point your form (Webflow, Typeform, HubSpot forms, a Next.js route, anything that can POST) at the production webhook URL:

   ```bash
   curl -X POST https://<your-n8n-host>/webhook/inbound-lead \
     -H "Content-Type: application/json" \
     -d @sample-payload.json
   ```

## Swap the parts

| Instead of | Use | Change |
|---|---|---|
| HubSpot | Salesforce, Pipedrive, Attio | swap the upsert node; mapping stays the same |
| Apollo | Clearbit, People Data Labs, Clay webhook | swap the HTTP Request node and the field paths in *Shape Enrichment* |
| Slack | Microsoft Teams, email | swap the alert node |
| Data table | Google Sheets, Supabase, Airtable | swap the log node |
| Claude | OpenAI, Gemini | swap the model sub-node; the prompt and schema stay |
