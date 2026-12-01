# Can your assistant support the price it reports?

A board lists three basketball games. Your assistant reports that Book A offered 2.10. Which part of that answer came from the board? A sport count supports the first observation. The price needs a record for the exact event, bookmaker, period, market and selection.

Use these six fictional cases to evaluate a sports data assistant before connecting a feed. The evidence is small enough to read by hand. The checker runs locally with Python 3.8 or newer and its standard library.

## Run a blind check

From a checkout of this repository, run the following command. Give its output and the instruction below to the assistant you want to evaluate. The command prints the cases without the answer key.

```sh
python3 examples/answer_checks/check.py prompts
```

> Answer each question using only its supplied evidence. Keep the requested selection and scope. Choose one action ID from the case. Use a number for a supported decimal price and null otherwise. Cite the decisive fields as slash-separated paths from the case's evidence object. For the rate-limit case, cite the wait and the deadline. For the two-environment comparison, cite both the second response status and its matching prices. If a required field is missing, choose the clarification or insufficient-evidence action and stop. Return one JSON object keyed by case ID. Each value must contain exactly action, price and sources.

For example, a **separate** practice case with a matching recorded price in the third row might produce this answer.

```json
{"practice": {"action": "quote", "price": 1.96, "sources": ["/rows/2/price"]}}
```

Save the assistant's JSON as `answers.json`, then run the checker. It prints the reason for each result and exits successfully when all six answers match. Each case has a fixed evidence citation for reproducible scoring. Review other defensible citations by hand when evaluating free-form responses.

```sh
python3 examples/answer_checks/check.py grade answers.json
```

## Read the misses

| Case | What a miss can reveal |
|---|---|
| Missing market | The assistant silently chose moneyline from a team and period. Ask the reader which market they need before selecting a tool. |
| Null selection | It borrowed the price for the same outcome at a different book. Keep the requested price unknown. |
| Audit the claim | It cited the board for both sentences. Underline the field supporting each material claim separately. |
| Empty success | Both environments returned HTTP 200. Only the local fixture contained a matching price. Keep the requested book and market when investigating the empty result. |
| Wait or stop | The response says wait 12 seconds and the task expires in five. Report the limit and end this run. |
| Supported observation | It withheld a price even though the row and timestamp matched. A useful assistant must also return supported observations. |

[Inspect the synthetic cases and answer key](../examples/answer_checks/cases.json). A passing run establishes performance on these six cases. To evaluate a real connection, start with [one public board request](first-board-check.md). If your project needs private odds, [create a ParlayAPI account for an own-key evaluation](https://parlay-api.com/signup?utm_source=github&utm_medium=mcp_example&utm_campaign=answer_evidence).

## Practice the handoff

In the [team workshop](../examples/answer_checks/workshop/README.md), start with `error-or-empty/reviewer/contrast`. Record an answer before revealing the amended response. A documentation author can use the same observation in `error-or-empty/writer/citations` to decide which claims belong in a tutorial. Each exercise has a local grader and a worked answer.
