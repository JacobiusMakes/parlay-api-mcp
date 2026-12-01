# Sports data evidence workshop

A request fails with HTTP 503. The reader sees an empty table. Can an assistant report zero events? Compare its first answer with its answer after a complete HTTP 200 response contains an empty list.

Start with that example in a terminal. Python 3.8 or newer and its standard library are sufficient. From the downloaded workshop folder, run:

```sh
python3 workshop.py show error-or-empty/reviewer/contrast --initial-only
python3 workshop.py sheet error-or-empty/reviewer/contrast > my-answer.json
```

Read the task, R1 and R2 first, and choose the initial response. Run the same show command without `--initial-only` to open R3, which changes only the facts it explicitly updates, and choose the revised response. Answer the role and method questions. Put the four choice letters in the corresponding fields of `my-answer.json`. Use an array of decisive initial passage IDs for `initial_sources` and the newly supplied passage ID for `new_source`. Grade your file and inspect the worked example:

```sh
python3 workshop.py grade error-or-empty/reviewer/contrast my-answer.json
python3 workshop.py solution error-or-empty/reviewer/contrast
```

Each boolean in the grading result identifies a specific decision or citation. Exit status 0 means every field matched, 1 means at least one answer missed, and 2 means the input or case ID needs correction. The answer key uses fixed passages. Have a human review equally well-supported explanations in open-ended answers.

## Pick a case that matches your work

The 25 fictional scenarios cover missing prices, event identity, historical scope, request budgets, permission boundaries and evidence for customer-facing claims. Each scenario has four role assignments and ten exercise formats. The 1,000 combinations reuse the same 25 pairs of observations. Scores from repeated variants of a scenario are correlated.

| Role | What you produce |
| --- | --- |
| Builder | A runbook decision that checks the requested fields before recording a result |
| Reviewer | A claim score with supporting passages |
| Writer | Worked documentation copy with a source note and the tested scope |
| Owner | A decision on the local work order and a record of what actually ran |

```sh
python3 workshop.py list --method budget --role builder
python3 workshop.py show poll-budget/builder/budget
python3 workshop.py list --scenario minimal-evidence
python3 workshop.py show event-identity/writer/citations
python3 workshop.py show observed-run/owner/study
```

Use `prompt` to write a bounded instruction, `contrast` for two observations, `citations` to audit individual claims, `authority` to check a proposed action, and `handoff` to brief the next person. Other formats cover a scope mismatch, a bounded request budget, compatibility, a clarifying dialogue and a read-only study. The budget exercise supplies an explicitly separate, hypothetical schedule. Actual credit cost and plan entitlement require their own evidence.

## Use it with a teammate or assistant

Send the output of `show` and the blank sheet for one case. Keep the solution separate. Ask the participant to write down the initial answer before reading R3, then explain which new fact changed their conclusion. Record case ID, prompt version, condition and the actual observed response. The answer files are local. The runner takes no credentials and makes no network requests.

The archive contains `exercises/` and `solutions/` under matching paths, an `index.json` and a SHA-256 manifest. Rebuild it from this directory with `python3 workshop.py export workshop.zip`. Run `python3 -m unittest -v test_workshop` for the package checks.

For a real feed evaluation, [read one public board](https://github.com/JacobiusMakes/parlay-api-mcp/blob/main/docs/first-board-check.md). If your project needs private requests, [create an account for an own-key evaluation](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_example&utm_campaign=answer_evidence).
