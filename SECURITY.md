# Security Policy

## Reporting a vulnerability

If you find a security problem in Deep Seek — for example, a script that could leak secrets, execute untrusted repository code, or write outside its intended output — please report it privately:

- Use GitHub's **private vulnerability reporting** on this repository (Security tab → *Report a vulnerability*), if it is enabled.
- Otherwise, open an issue asking for a private contact, **without** technical details.

Please include the affected script or document, the version or commit, steps to reproduce, and the impact. **Never include real credentials** in a report; use synthetic values.

We aim to acknowledge reports within 7 days and to agree on a disclosure timeline with you.

## Scope

In scope:

- The scripts in `scripts/` (e.g. output that reveals full secret values, command injection via file names or repository content, execution of repository-supplied binaries, writes to unexpected locations).
- Guidance in `SKILL.md` or `references/` that would lead an agent to take unauthorized or destructive actions, or to expose sensitive data.

Out of scope:

- Findings an agent produced while auditing *your* code (report those to that project).
- Behavior of third-party agents or tools that Deep Seek invokes (npm, pip-audit, etc.).

## Supported versions

Security fixes are made on the latest release.

## Design commitments

- Scripts are read-only with respect to the audited project and use only the Python standard library.
- Secret values are redacted in all script output and rejected by the report validator.
- Package-manager binaries committed inside an audited repository are not executed unless the user explicitly allows it.
