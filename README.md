# AI receipt

By **Swaroop Gurivilli** · [Try the live demo](https://sgurivilli.github.io/ai-receipt/)

A receipt for patients that shows what an AI assistant saw in their medical record, what it was refused, and lets them answer back.

> Scheduling assistant (AI) used your record to book your follow-up visit.
> It saw: your visit date and time.
> It also asked for the reason for your visit, your medications and your diagnoses. We blocked that.
> You told us not to share your doctor's name. We didn't.

## Try it

- **App:** open the [live demo](https://sgurivilli.github.io/ai-receipt/). Tap **Don't share** on a line, then run the assistant again.
- **Gateway demo:** run `python3 ai_receipt.py`. It needs Python 3.9 or later and no packages.
- **Tests:** run `python3 -m unittest`. GitHub also runs them on every pull request and every push to `main`.

## How it works

A small gateway sits between the AI agent and the record.

1. The gateway assigns each agent's purpose. The agent can't claim its own.
2. Anything not listed for that purpose is blocked.
3. The patient's answers can only remove access, never add it.
4. The log holds field names, never medical values or text written by the agent.
5. The receipt is written from the gateway's log, not the AI's own account.

In the Python demo, log entries are hash-chained and the newest fingerprint is kept apart from the log. Edited, reordered, or deleted entries are detected.

## Limits

- This is a demo, not a product. All patient data is made up, and the agents are scripts, not live AI models.
- It is not connected to any health system and has not been reviewed for HIPAA compliance.
- The gateway only sees requests that pass through it.
- Someone who controls both the log and the stored fingerprint could rebuild the chain. A real system would keep proof somewhere else.
- Agents are identified by a plain ID. A real gateway would verify each agent, for example with signed tokens or mutual TLS.
- It covers office tasks such as scheduling and billing. Hiding data from clinical AI, such as a drug interaction checker, could cause harm.

## Privacy

The live demo has no analytics and loads nothing from other companies. Your taps stay in your browser. GitHub hosts the page and may log visits.

## Ownership

Copyright (c) 2026 Swaroop Gurivilli. All rights reserved. See [LICENSE](LICENSE).
