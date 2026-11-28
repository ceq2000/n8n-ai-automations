# AI Process Automation with n8n

Production-ready n8n workflows that put AI to work inside real business processes: intake, triage, enrichment, decisions, hand-offs and reporting. Every workflow here is importable, documented, tested and free of credentials.

> **Need something like this for your business?** I design and build AI automations end to end, from mapping the process to running it in production.
> [Hire me on Upwork](https://www.upwork.com/freelancers/~017a0024bb2f05f1a2) · [ceq2000.github.io](https://ceq2000.github.io/) · [carlos-quinones-site.vercel.app](https://carlos-quinones-site.vercel.app/#approach) · [w3basics.vercel.app](https://w3basics.vercel.app/)

## Workflows

| # | Workflow | Process it automates | AI's job | Integrations |
|---|---|---|---|---|
| 01 | [AI Inbound Lead Triage](./workflows/01-inbound-lead-triage/) | Form lead → qualify → enrich → score → route → CRM → log | Scores fit 0-100 against a written rubric and explains why | Apollo, Claude, Slack, HubSpot, Data Tables |
| 02 | [AI Event Radar](./workflows/02-ai-event-radar/) | Weekly event research → vet → dedupe → Slack approval → publish a live calendar | Extracts and vets events from search results, scores fit 0-100, writes EN/ES copy | Tavily, Claude, Slack, GitHub, [EventRadar](https://github.com/ceq2000/eventradar) ([live demo](https://eventradar-three.vercel.app/)) |
| 03 | *coming soon* | | | |

## How I build automations

1. **Map the process first.** Find the step that costs the most time or the most money when it goes wrong, and start there.
2. **Use AI only for judgment.** Rules handle what rules can. The model gets the fuzzy part (classify, score, extract, draft) and returns structured JSON, never free text that the next step has to guess at.
3. **Make decisions explainable.** Every AI step returns its reasoning, and every run is logged, so the team can audit results and tune them.
4. **Fail soft.** Retries, continue-on-error and a fallback path on every branch. A flaky API never silently drops a record.
5. **Ship it safe.** No secrets in exports. Each workflow comes with setup steps, a sample payload and a test trigger you can run in one click.

## Repository layout

```text
workflows/
  01-inbound-lead-triage/
    workflow.json          # import into n8n
    README.md              # problem, diagram, design notes, setup
    sample-payload.json    # test input
  02-ai-event-radar/
    workflow.json
    README.md
    sample-search-result.json
scripts/
  sanitize_workflow.py     # strips credentials and ids, blocks secrets
.github/workflows/
  secret-scan.yml          # CI: fails the build if a secret slips in
```

## Using a workflow

1. Open the workflow's folder and read its README.
2. In n8n, choose *Import from File* and select `workflow.json`.
3. Add your own credentials (each README lists them), then run the test trigger.

## Adding a workflow

```bash
# 1. export from n8n (Download), then sanitize it into a new folder
python scripts/sanitize_workflow.py ~/Downloads/My_Workflow.json workflows/03-my-workflow/workflow.json
# 2. confirm nothing sensitive is left
python scripts/sanitize_workflow.py --check workflows/
# 3. copy the README structure from workflow 01 and add a row to the table above
```

## License

MIT. See [LICENSE](./LICENSE).
