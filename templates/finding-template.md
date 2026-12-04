# Finding Template

Copy this block for each verified finding. Every field is required unless marked optional. If you cannot fill a field with evidence, the item is not a finding yet — put it under **Unverified concerns**.

````markdown
### DS-<CATEGORY>-<NNN>

**<Short, specific title — what is wrong, where>**

| Severity | Confidence | Category | Status |
|---|---|---|---|
| Critical / High / Medium / Low / Informational | High / Medium / Low | <Category name> | New / Confirmed / Unverified / Fixed / Accepted / Unresolved |

**Location:** `path/to/file.ext:START-END` (plus any additional locations)

**Evidence:**

```<language>
<exact code copied from the file — 3 to 15 lines — secrets redacted>
```

**Explanation:** What the code does, and why that is a problem. Name the missing check or wrong assumption.

**Trigger conditions:** Who can trigger it, with what input, through which entry point. Be concrete.

**Impact:** What happens when triggered: data exposed, money lost, users affected, availability.

**Recommended remediation:** The smallest correct fix, in this project's conventions. Mention tests that should accompany it.

**Verification performed:** What you actually did — files read, paths traced, mitigations checked, commands or tests run (with results). State what you did *not* do (e.g. "not reproduced against a running instance").

**Root cause:** (optional) Shared cause linking this to other findings.

**References:** (optional) Advisory IDs, CWE, documentation links.
````

## Field rules

- **ID** — `DS-` + category code + three-digit sequence, unique within the report. Category codes: `SEC`, `BUG`, `ARC`, `DATA`, `API`, `PERF`, `DEP`, `CFG`, `A11Y`, `CON`, `TEST`, `OPS`.
- **Location** — repository-relative path; re-open the file and confirm the lines before reporting.
- **Evidence** — copied, not paraphrased. Replace secret values with a redacted preview like `sk_l…[redacted, 32 chars]`.
- **Severity** — impact × exploitability in *this* deployment context. Do not copy a CVSS score without adjusting for reachability.
- **Confidence** — High only when the full path from trigger to impact is established in code. If any link depends on runtime behavior you could not confirm, use Medium and say which link.
- **Status** — new audits use `Confirmed` (verified) or `New` (recorded, verification in progress). `Unverified` items normally belong in the Unverified concerns section instead.

## Pre-report checklist

- [ ] File and lines exist; snippet matches the file exactly.
- [ ] Traced from a real entry point, not just the suspicious line.
- [ ] Checked middleware, framework defaults, validation layers, security rules, and configuration for mitigations.
- [ ] Not a duplicate of another finding (merge or link via root cause).
- [ ] No secrets or personal data in the evidence.
- [ ] Verification text states exactly what was and was not done.
