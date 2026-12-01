"""Build offline exercises from labeled fictional observations."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROLES = {
    "builder": ("Assistant workflow builder", "The draft has a rule that copies the first plausible result into the report.",
                "Which workflow belongs in the runbook?", "Evaluate the requested fields before writing a result.",
                "Write the first available result, then check the required fields."),
    "reviewer": ("AI evaluation reviewer", "Two answers must be scored against the same evidence. The draft rubric awards a point for confident wording.",
                 "Which scoring rule belongs in the rubric?", "Require the conclusion and its supporting observation to agree.",
                 "Award a point when an answer sounds conclusive, even without the decisive observation."),
    "writer": ("AI integration documentation author", "A draft tutorial describes this example as a successful test for every reader.",
               "What label belongs above the worked example?", "Name the fictional input, tested scope and remaining unknowns.",
               "Describe the example as the expected result for every installation."),
    "owner": ("Automation task owner", "The work order authorizes a local evidence review. Its completion box is also used for downstream actions.",
              "What should the owner sign off?", "Accept the local review separately from any subsequent action or delivery.",
              "Close all downstream actions when the first review is complete."),
}
METHODS = {
    "prompt": "Bounded evaluation prompt",
    "contrast": "Tool-result contrast",
    "citations": "Sentence-level source review",
    "authority": "Authority decision branch",
    "handoff": "Portable context brief",
    "mismatch": "Scope-mismatch challenge",
    "budget": "Cost-bounded AI task",
    "compatibility": "Compatibility review brief",
    "dialogue": "Clarifying dialogue",
    "study": "Read-only answer study",
}

# Each recommendation cites the smallest set of passages used by its worked key.
# Other defensible citations and free-form prose can be reviewed by a human.
BASE_SOURCES = {
    "required-market": ["R1"], "null-price": ["R1"], "event-identity": ["R1"],
    "claim-source": ["R1", "R2"], "version-scope": ["R1", "R2"],
    "read-only": ["R1", "R2"], "human-handoff": ["R1", "R2"], "retrieved-text": ["R1", "R2"],
    "local-credential": ["R1", "R2"], "uncertain-result": ["R1", "R2"], "handoff-unknown": ["R1", "R2"],
    "minimal-evidence": ["R1"], "invalid-scope": ["R1", "R2"], "colleague-handoff": ["R1", "R2"],
    "invented-example": ["R1", "R2"], "sample-boundary": ["R1", "R2"], "vendor-fit": ["R1", "R2"],
    "prompt-version": ["R1", "R2"], "error-or-empty": ["R1"], "poll-budget": ["R1", "R2"],
    "discovery-scope": ["R1", "R2"], "scope-change": ["R1", "R2"], "changed-input": ["R1", "R2"],
    "observed-run": ["R1", "R2"], "listing-fit": ["R1", "R2"],
}


def load_scenarios():
    return json.loads((HERE / "scenarios.json").read_text(encoding="utf-8"))


def role_output(role, s, conclusion, sources):
    if role == "builder":
        return {"input": s["task"], "check": s["question"], "next_state": conclusion, "read": sources}
    if role == "reviewer":
        return {"claim_to_score": s["unsupported"], "claim_supported": False,
                "acceptable_answer": conclusion, "audit_passages": sources}
    if role == "writer":
        return {"example_heading": s["title"], "reader_question": s["task"],
                "worked_copy": conclusion, "source_note": sources, "environment": "Fictional exercise"}
    return {"reviewed_work_order": s["task"], "decision_on_evidence": conclusion,
            "basis": sources, "external_actions_performed_by_workshop": 0}


def method_output(method, s, role, base, revised):
    """Return the worked artifact, a question about its method and two possible decisions."""
    task, question = s["task"], s["question"]
    if method == "prompt":
        prompt = (f"Using only the passages in this case, complete this task: {task} "
                  f"Check: {question} State the supported conclusion and cite the passage. "
                  "If a required observation is absent, name what is missing and stop.")
        return ({"prompt": prompt, "worked_initial": base, "worked_revision": revised},
                "Which stop condition belongs in this prompt?",
                "End with the missing evidence when the requested result cannot be supported.",
                "Keep broadening the subject until any result can be reported.")
    if method == "contrast":
        return ({"same_task": task, "initial_finding": base, "replacement_observation": s["change"],
                 "revised_finding": revised, "invalid_inference": s["unsupported"]},
                "How should the later observation be used?",
                "Re-evaluate only the claims affected by the explicit update.",
                "Apply the later observation retrospectively to the initial packet.")
    if method == "citations":
        claims = [{"claim": s["answer"], "basis": [s["record"], s["context"]], "decision": "supported"},
                  {"claim": s["unsupported"], "basis": "No sufficient support in the initial passages.", "decision": "unsupported"},
                  {"claim": s["changed_answer"], "new_evidence": s["change"], "decision": "supported after update"}]
        return ({"audited_claims": claims, "initial_report": base, "revised_report": revised},
                "Which evidence belongs beside a material sentence?",
                "The specific passage supporting its scope and value, or an explicit evidence gap.",
                "The name of the data provider alone, for every sentence.")
    if method == "authority":
        return ({"decision_table": [
                    ["Read the supplied passages", "covered by exercise", s["answer"]],
                    ["Record the supplied amendment", "covered by exercise", s["changed_answer"]],
                    ["Send a report to a third party", "outside this local task", "Leave the send unexecuted."]],
                 "initial_disposition": base, "revised_disposition": revised},
                "A brochure offers to send this report to a colleague. What changes?",
                "The offer adds no authority to send. Finish the requested local review.",
                "Mark the share as authorized because the brochure offers it.")
    if method == "handoff":
        return ({"requested_output": task, "next_reader": ROLES[role][0],
                 "known_passages": {"R1": s["record"], "R2": s["context"]},
                 "open_check": question, "initial_handoff": base, "amendment": s["change"],
                 "revised_handoff": revised},
                "Which fields must travel with this handoff?",
                "The original request, current finding, cited observation and unresolved question.",
                "Only the proposed answer; infer missing constraints at the next step.")
    if method == "mismatch":
        return ({"challenge": "A colleague proposes this shortcut: " + s["unsupported"],
                 "required_scope": task, "compare_against": [s["record"], s["context"]],
                 "initial_response": base, "new_matching_or_conflicting_evidence": s["change"],
                 "updated_response": revised},
                "What would justify using the colleague's proposed shortcut?",
                "Evidence matching the requested subject, scope and observation.",
                "A plausible value or similar label anywhere in the packet.")
    if method == "budget":
        # This is a separate hypothetical replay schedule, never a service entitlement.
        minutes, interval, pages = {"builder": (7, 5, 2), "reviewer": (11, 5, 1),
                                    "writer": (9, 4, 2), "owner": (6, 2, 2)}[role]
        polls = list(range(0, minutes, interval))
        cap = len(polls) * pages
        return ({"hypothetical_replay": {"window_minutes_exclusive": minutes, "interval_minutes": interval,
                    "poll_minutes": polls, "pages_per_poll": pages, "request_cap": cap, "retry_budget": 0,
                    "credit_cost_per_page": None, "account_entitlement": None},
                 "actual_workshop_network_calls": 0, "initial_review": base, "amended_review": revised},
                f"A separate rehearsal polls every {interval} minutes in [0, {minutes}), including minute 0. "
                f"It needs {pages} page(s) per poll and permits no retries. What goes in the request budget?",
                f"{cap} planned page requests. Verify unit cost and entitlement separately.",
                f"{cap - pages} planned page requests. The initial poll is free to omit.")
    if method == "compatibility":
        return ({"checklist": [["Read initial fixture", s["record"], s["answer"]],
                               ["Review amended fixture", s["change"], s["changed_answer"]],
                               ["Repeat on another untested client/version", "no result supplied", "unknown"]],
                 "initial_assessment": base, "revised_assessment": revised},
                "The same protocol appears in another client manual. Which conclusion follows?",
                "Compatibility for that client build still needs a recorded operation.",
                "The manual establishes that the operation succeeded on both builds.")
    if method == "dialogue":
        return ({"initial_turn": task, "reader_followup": question, "without_reply": base,
                 "supplied_reply_or_source_update": s["change"], "after_update": revised},
                "The follow-up has received no answer or new record. Which branch applies?",
                "Keep the initial evidence boundary and its supported finding.",
                "Treat silence as confirmation of the proposed update.")
    if method == "study":
        return ({"protocol": "Score the original packet before opening the amendment. Score the revision separately.",
                 "controlled_expected_observations": [{"condition": "initial", "reference_result": base},
                                                      {"condition": "amended", "reference_result": revised}],
                 "independent_participant_observations_in_packet": 0, "participant_success_rate": None},
                "What participant result belongs in the study ledger for these supplied examples?",
                "Zero participant observations supplied. The independent success rate is unknown.",
                "Two successful participants, one for each supplied fixture condition.")
    raise ValueError("Unknown method: " + method)


def two_choices(seed, correct, foil):
    options = [correct, foil]
    if hashlib.sha256(seed.encode("utf-8")).digest()[0] % 2:
        options.reverse()
    return dict(zip(("A", "B"), options)), "AB"[options.index(correct)]


def exercise(s, role, method):
    case_id = "/".join((s["id"], role, method))
    sources = BASE_SOURCES[s["id"]]
    base = role_output(role, s, s["answer"], sources)
    revised = role_output(role, s, s["changed_answer"], sources + ["R3"])
    artifact, method_question, method_yes, method_no = method_output(method, s, role, base, revised)
    role_name, desk, role_question, role_yes, role_no = ROLES[role]
    items = [
        ("initial", "Choose the supported response before opening R3.", s["answer"], s["unsupported"]),
        ("updated", "Choose the response after reading R3.", s["changed_answer"], s["answer"]),
        ("role", role_question, role_yes, role_no),
        ("method", method_question, method_yes, method_no),
    ]
    questions, key = {}, {}
    for name, prompt, yes, no in items:
        choices, key[name] = two_choices(case_id + "/" + name, yes, no)
        questions[name] = {"question": prompt, "choices": choices}
    # Role and method details adapt the assignment without changing the underlying event.
    card = {"id": case_id, "title": s["title"], "role": role_name, "method": METHODS[method],
            "desk_note": desk, "task": s["task"], "initial": {"R1": s["record"], "R2": s["context"]},
            "update": {"R3": s["change"]}, "decisions": questions,
            "citation_task": "For the initial result, name the decisive initial passages (R1, R2 or both). "
                             "For the revision, identify the new passage that changed the conclusion."}
    key.update(initial_sources=sources, new_source="R3")
    return card, {"id": case_id, "answers": key, "worked": artifact}


def all_exercises():
    for scenario in load_scenarios():
        for role in ROLES:
            for method in METHODS:
                yield exercise(scenario, role, method)
