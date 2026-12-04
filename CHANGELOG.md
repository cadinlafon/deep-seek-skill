# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [1.0.0] — 2026-12-04

### Added

- `SKILL.md` operating manual: nine-phase audit methodology, five audit modes, three depth levels, severity/confidence/status model, read-only permission model, remediation and re-verification workflow.
- Twelve category checklists in `references/` and fourteen stack guides in `references/stacks/`.
- Scripts (Python 3.8+, standard library only):
  - `detect-stack` — languages, frameworks, package managers, platforms, entry points.
  - `detect-secrets` — redacted secret scanning with placeholder and public-key classification, JWT role detection, git-tracking status.
  - `dependency-audit` — runs installed package-manager audit tools read-only; refuses repo-committed package-manager binaries by default.
  - `audit-summary` — report validation (including unredacted-secret detection), statistics, Markdown/HTML/JSON rendering, report comparison.
- JSON report schema (`schemas/audit-report.schema.json`) and documentation.
- Report, finding, and remediation-plan templates; example report in JSON, Markdown, and HTML.
- Documentation: installation (native and adapter), usage, methodology, compatibility, report schema.
- Test suite generating fixture projects at runtime (Node monorepo, FastAPI, Django, Firebase, Go, Laravel, Rust/Cloudflare, unsupported stack, secrets project).
