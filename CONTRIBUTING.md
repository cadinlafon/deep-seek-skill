# Contributing to Deep Seek

Thank you for helping make code audits more accurate. Deep Seek's value comes from precision: guidance that finds real problems and avoids false alarms. Contributions should serve that goal.

## Good contributions

- **False-positive notes**: patterns that look dangerous but are safe in a specific framework or configuration, with an explanation.
- **Stack guidance**: concrete, verifiable checks for a technology (framework behavior, default settings, common misconfigurations), with the version they apply to when behavior changed between versions.
- **Script improvements**: better detection, new ecosystems, clearer output, with tests.
- **Methodology fixes**: places where the instructions could lead an agent to over-report, under-report, or act without permission.

## Ground rules

1. **Accuracy over volume.** Every claim about framework behavior must be correct for the versions you name. Link documentation in the PR description.
2. **No generic advice.** "Validate input" is not a checklist item; "FastAPI response models don't exclude fields unless `response_model` is set" is.
3. **Keep `SKILL.md` lean.** Detail belongs in `references/`. `SKILL.md` must stay under 500 lines.
4. **Scripts stay read-only and dependency-free.** Python 3.8+ standard library only. No network calls except running the project's own installed audit tools. Never print a full secret.
5. **No real secrets anywhere** — not in fixtures, tests, examples, or issues. Tests build synthetic secrets at runtime by concatenation.
6. **Exit codes and output formats are an interface.** Changing them is a breaking change; document it in `CHANGELOG.md`.

## Development

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git
cd deep-seek-skill
python3 -m unittest discover -s tests -v
```

If you change the example report JSON, regenerate the rendered examples:

```bash
python3 scripts/audit-summary examples/sample-audit-report.json --format md -o examples/sample-audit-report.md
python3 scripts/audit-summary examples/sample-audit-report.json --format html -o examples/sample-audit-report.html
```

If you change validation enums, update `schemas/audit-report.schema.json` too (a test checks they match).

## Adding a stack guide

1. Create `references/stacks/<name>.md`, organized by audit category, with a **False positives** section.
2. Add it to `references/stacks/README.md` and the README support table.
3. If `detect-stack` should recognize the technology, add detection and a test fixture.

## Pull requests

- One topic per PR.
- Describe what changed and why, and how you verified it.
- All tests must pass.
- Update `CHANGELOG.md` under an `Unreleased` heading.

## Code of conduct

Be respectful and constructive. Assume good faith. Focus feedback on the work.
