# Document Review Rubric

Use only the sections that match the document type and audience.

## 1. Universal checks (every document)
- **Purpose up front:** First 3-5 lines state what this document is for, who it is for, and what it covers/excludes.
- **Logical order:** Prerequisites and context come before steps; decisions come before details.
- **Concrete over vague:** Replace subjective words ("fast", "user-friendly", "robust", "various") with measurable criteria, exact names, or concrete examples.
- **Internal consistency:** Terms, IDs (`R1`, `UC01`, `FR-01`), counts, and status values match across headings, tables, and prose.
- **Scannability:** Long walls of text split into short sections, lists, or tables; no orphan placeholders (`TODO`, `TBD`, `...`, or unresolved `[Needs input: ...]` / `[Cần bổ sung: ...]`).

## 2. By document type
- **README / Onboarding:** Prerequisites (runtime/OS), exact install/run/test commands, env vars (no real secrets), project layout, and troubleshooting for the most likely failure.
- **Spec / Proposal / SRS:** Clear scope (in/out), actors/roles, testable acceptance criteria, error & edge-case flows, open questions separated from decided behavior.
- **ADR:** Context & constraints, real options considered with trade-offs (not a one-option justification), clear decision, and consequences (including migration/rollback cost).
- **User Guide:** Written in the user's vocabulary (not DB/API internals), exact UI labels, step-by-step actions with expected visible outcome, and honest notes for unsupported/broken controls.
- **Runbook / Ops:** Trigger/symptom, immediate triage commands, safe rollback/mitigation steps, escalation/owner, and verification command to confirm recovery.
