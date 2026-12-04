# Report Schema and Export Formats

Deep Seek reports have one canonical structure: the JSON format defined in [schemas/audit-report.schema.json](../schemas/audit-report.schema.json). Markdown and HTML exports are rendered from that JSON by `scripts/audit-summary`, so all three formats contain the same finding information.

When an agent displays a report in chat (the default), it writes Markdown directly following [templates/audit-report.md](../templates/audit-report.md). When the user asks for an export, the agent builds the JSON and renders the other formats from it.

## Producing exports

```bash
python3 scripts/audit-summary --template > report.json        # empty skeleton to fill in
python3 scripts/audit-summary report.json                     # validate + statistics
python3 scripts/audit-summary report.json --format md   -o report.md
python3 scripts/audit-summary report.json --format html -o report.html
python3 scripts/audit-summary report.json --format json -o report.normalized.json
python3 scripts/audit-summary report.json --compare previous.json
```

Validation runs before every render. An invalid report renders nothing and exits with code `1`. Validation also **rejects reports whose evidence contains unredacted secrets** in common formats, and warns on absolute claims such as "completely secure" (`--strict` turns warnings into errors).

## Category codes

| Code | Category | Checklist |
|---|---|---|
| `SEC` | Security | [references/security.md](../references/security.md) |
| `BUG` | Bugs and application logic | [references/bug-analysis.md](../references/bug-analysis.md) |
| `ARC` | Architecture and maintainability | [references/architecture.md](../references/architecture.md) |
| `DATA` | Data integrity and database security | [references/data-integrity.md](../references/data-integrity.md) |
| `API` | API and external integrations | [references/api-integrations.md](../references/api-integrations.md) |
| `PERF` | Performance and resource management | [references/performance.md](../references/performance.md) |
| `DEP` | Dependencies and supply chain | [references/dependencies.md](../references/dependencies.md) |
| `CFG` | Configuration and deployment | [references/configuration.md](../references/configuration.md), [references/deployment.md](../references/deployment.md) |
| `A11Y` | Accessibility and compatibility | [references/accessibility.md](../references/accessibility.md) |
| `CON` | Code consistency and duplication | [references/code-consistency.md](../references/code-consistency.md) |
| `TEST` | Testing and coverage | [references/testing.md](../references/testing.md) |
| `OPS` | Operational reliability and error handling | [references/operational-reliability.md](../references/operational-reliability.md) |

Finding IDs: `DS-<CODE>-<NNN>`, e.g. `DS-SEC-001`. Unverified concerns may use `DS-UC-<NNN>`.

## Top-level structure

```jsonc
{
  "schema_version": "1.0",                 // required, exactly "1.0"
  "tool": { "name": "deep-seek", "version": "1.0.0" },
  "audit": {
    "title": "…",
    "target": "repo/ or path or diff",     // required
    "mode": "Full Audit",                  // required: Full Audit | Security Audit | Bug Hunt | Deep Investigation | Change Review
    "depth": "Deep",                       // required: Quick | Standard | Deep
    "scope_notes": "…",
    "categories": ["SEC", "BUG"],          // categories in scope (default: all 12)
    "commit": "abc1234", "date": "YYYY-MM-DD", "auditor": "agent + model",
    "previous_report": "path or title"
  },
  "summary": {
    "executive_summary": "…",              // required, non-empty
    "root_causes": [ { "title": "…", "description": "…", "finding_ids": ["DS-SEC-001"] } ]
  },
  "findings": [ /* Finding objects, see below */ ],
  "unverified_concerns": [
    { "id": "DS-UC-001", "title": "…", "category": "SEC",
      "location": { "file": "…", "start_line": 1 },
      "description": "…", "what_would_confirm": "…" }
  ],
  "coverage": {
    "files_reviewed": ["…"],                                        // required
    "files_excluded": [ { "path": "…", "reason": "…" } ],
    "categories_completed": ["SEC"],                                // required
    "categories_skipped": [ { "category": "A11Y", "reason": "…" } ], // required
    "tools_executed": [ { "name": "…", "command": "…", "result": "…" } ], // required
    "tests_executed": [ { "command": "…", "result": "…" } ],        // required
    "checks_skipped": [ { "name": "…", "reason": "…" } ]
  },
  "limitations": ["…"]                     // required
}
```

## Finding object

| Field | Type | Required | Notes |
|---|---|---|---|
| `id` | string | yes | `DS-<CODE>-<NNN>`, unique |
| `title` | string | yes | Specific: what and where |
| `severity` | enum | yes | `Critical`, `High`, `Medium`, `Low`, `Informational` |
| `confidence` | enum | yes | `High`, `Medium`, `Low` |
| `category` | enum | yes | Category code |
| `status` | enum | yes | `New`, `Confirmed`, `Unverified`, `Fixed`, `Accepted`, `Unresolved` |
| `location` | object | yes | `{ file, start_line?, end_line? }` — lines strongly expected (warning if absent) |
| `additional_locations` | array | no | Other locations involved |
| `evidence` | object | yes | `{ language?, code }` — exact code, secrets redacted |
| `explanation` | string | yes | |
| `trigger` | string | yes | How it can be triggered |
| `impact` | string | yes | |
| `remediation` | string | yes | |
| `verification` | string | yes | What was actually done, and what was not |
| `root_cause` | string | no | |
| `references` | array of string | no | CWE, advisories, docs |
| `fix_notes` | string | no | Added after remediation; original evidence is kept |

## Statistics (computed, not stored)

`audit-summary --format json` adds a `statistics` object: totals, open findings, counts by severity/confidence/status/category, unverified concerns, categories in scope vs completed, files reviewed/excluded, tools and tests run. Statistics are derived from the report, so they cannot disagree with it.

## Comparing with a previous report

`--compare previous.json` matches findings by ID, then by `(category, file, title)`. It lists matched findings (with severity changes), findings new in the current report, and findings absent from it. **Absent does not mean fixed** — the agent must confirm against current code before marking anything `Fixed`.

## Versioning

`schema_version` changes only on breaking changes. Additional optional fields may be added in minor releases; consumers should ignore unknown fields.
