# Installation

Deep Seek is an [Agent Skills](https://agentskills.io/specification)–format skill: a folder named `deep-seek` containing `SKILL.md` plus supporting references, scripts, and templates. Agents that support Agent Skills discover it when the folder is placed in one of their skill directories.

**Requirements**

- An agent that supports Agent Skills (see [compatibility.md](compatibility.md)), or any agent that can follow instructions from a file (fallback below).
- Python 3.8+ for the helper scripts (standard library only, nothing to `pip install`). The skill still works without Python, but the agent must do stack detection and secret scanning by reading files, and must record the scripts as unavailable.
- Optional: the project's own audit tools (`npm`, `pnpm`, `yarn`, `pip-audit`, `cargo-audit`, `govulncheck`, `composer`, `bundle-audit`). Deep Seek uses them if installed and never installs them.

> The folder must be named `deep-seek` (matching the `name` field in `SKILL.md`). Some agents require this; all accept it.

## Option A — GitHub CLI (`gh skill`, works for many agents)

GitHub CLI 2.90+ includes `gh skill` (in preview). It installs skills into the right directory for a chosen agent.

When given a remote repository name, `gh skill install` only discovers skills under `skills/*/SKILL.md` or `*/SKILL.md`, so it reports "no skills found" for this repository (which keeps `SKILL.md` at the root so a plain `git clone` works). Install from a local clone instead:

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git /tmp/deep-seek
```

```bash
gh skill install --from-local /tmp/deep-seek deep-seek --agent claude-code --scope user
```

Replace `claude-code` with your agent: `codex`, `gemini-cli`, `cursor`, `github-copilot`, and many others (`gh skill install --help` lists them). `--scope project` installs into the current repository instead of your home directory.

Tested with gh 2.98.0: `--from-local` with `--agent claude-code --scope project` installed to `.claude/skills/deep-seek/`, and `--agent codex --scope project` to `.agents/skills/deep-seek/`. The remote form (`gh skill install cadinlafon/deep-seek-skill`) was also tried and does not find the skill.

## Option B — git clone (manual)

Clone directly into the agent's skill directory.

### Claude Code

```bash
# Personal (all projects)
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.claude/skills/deep-seek
```

```bash
# Project only (commit it to share with your team)
git clone https://github.com/cadinlafon/deep-seek-skill.git .claude/skills/deep-seek
```

Claude Code loads skills at startup; start a new session after installing.

### OpenAI Codex

Codex scans `.agents/skills` from the working directory up to the repo root, and `~/.agents/skills` for user scope.

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.agents/skills/deep-seek
```

Restart Codex if the skill does not appear.

### Gemini CLI

Gemini CLI discovers skills in `~/.gemini/skills/` (or the `~/.agents/skills/` alias) and `.gemini/skills/` / `.agents/skills/` in a workspace.

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.gemini/skills/deep-seek
```

Alternatively, clone anywhere and run `gemini skills link <path>`. Confirm with `/skills` inside Gemini CLI.

### Cursor

Cursor discovers skills in `.cursor/skills/` and also reads `.claude/skills/` and `.codex/skills/`.

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git .cursor/skills/deep-seek
```

### GitHub Copilot (CLI, cloud agent, VS Code agent mode)

Project skills live in `.github/skills/`; personal skills in `~/.copilot/skills/`.

```bash
git clone https://github.com/cadinlafon/deep-seek-skill.git ~/.copilot/skills/deep-seek
```

## Option C — Agents without Agent Skills support (adapter)

Any agent that reads a project instruction file (`AGENTS.md`, `.cursorrules`, `.windsurfrules`, `CONVENTIONS.md`, etc.) can use Deep Seek by reference. Clone it somewhere stable, then add to that file:

```markdown
## Code audits
When asked to audit, review, security-check, or bug-hunt this codebase, read and follow
/absolute/path/to/deep-seek/SKILL.md. Load files under its references/ directory only when
the current audit category needs them. Audits are read-only unless I explicitly ask for fixes.
```

This is an adapter, not native support: the agent loads the instructions because you told it to, not through skill discovery.

## Verify the installation

From the skill directory:

```bash
python3 scripts/detect-stack . && python3 -m unittest discover -s tests
```

Then ask your agent something like *"What skills do you have for auditing code?"* or invoke it directly (`/deep-seek` in agents that expose skills as slash commands).

## Updating

```bash
git -C ~/.claude/skills/deep-seek pull
```

(Adjust the path for your agent.) With `gh skill`, use `gh skill update`.

## Uninstalling

Delete the `deep-seek` folder from the skill directory.

## Do not commit the skill's tests into audited projects

If you install at project scope, the skill folder includes `tests/` and `examples/`. They are harmless, but Deep Seek excludes its own folder when auditing; add the skill path to your audit exclusions if you install it inside the repository being audited.
