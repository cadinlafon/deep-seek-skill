# Compatibility

Deep Seek follows the open [Agent Skills specification](https://agentskills.io/specification): a directory whose name matches the `name` field, containing `SKILL.md` with YAML frontmatter (`name`, `description`) and optional `scripts/`, `references/`, and other files.

"Native" below means the agent discovers skills from a directory on its own. It does **not** mean every agent behaves identically — tool permissions, script execution, and how aggressively skills auto-trigger differ by agent.

## Support matrix

| Agent | Support | Skill locations | Notes |
|---|---|---|---|
| Claude Code | Native | `~/.claude/skills/`, `.claude/skills/` | Skill can be invoked by name (`/deep-seek`) or triggered by description. |
| OpenAI Codex | Native | `~/.agents/skills/`, `.agents/skills/` (scanned up to repo root) | Restart if not detected. |
| Gemini CLI | Native | `~/.gemini/skills/` or `~/.agents/skills/`; `.gemini/skills/` or `.agents/skills/` | `gemini skills link <path>`; verify with `/skills`. |
| Cursor | Native | `.cursor/skills/`; also reads `.claude/skills/`, `.codex/skills/` | Check Cursor's docs for user-level locations in your version. |
| GitHub Copilot (CLI, cloud agent, VS Code/Visual Studio/JetBrains agent mode) | Native | `.github/skills/`, `~/.copilot/skills/`; VS Code also reads `.claude/skills/`, `.agents/skills/` | Coverage varies by Copilot surface. |
| Other agents supported by `gh skill install` (Amp, Cline, Goose, OpenCode, Warp, Roo Code, Junie, and more) | Via installer | Agent-specific; `gh skill install --from-local <clone> deep-seek --agent <id>` chooses it | Behavior depends on each agent's skill implementation. Not individually tested. |
| Agents without skills support | Adapter | Reference `SKILL.md` from the agent's instruction file | See [installation.md](installation.md#option-c--agents-without-agent-skills-support-adapter). |

Sources: the official documentation for [Codex](https://developers.openai.com/codex/skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Cursor](https://cursor.com/docs/skills), and [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills), checked December 2026. Skill directory conventions are still evolving; if a path here stops working, check your agent's current documentation.

## What was actually tested

| Check | Result |
|---|---|
| `SKILL.md` frontmatter valid per spec rules (name format, length, description length) | Automated test (`tests/`) |
| `git clone` from GitHub into `.../skills/deep-seek`, then the test suite inside the clone | Passes |
| `gh skill install --from-local <clone> deep-seek` with gh 2.98.0 (`--dir`, `--agent claude-code`, `--agent codex`) | Installed to the expected agent directories with all supporting files |
| `gh skill install cadinlafon/deep-seek-skill` (remote form) | **Does not work**: gh's remote discovery does not look for a root-level `SKILL.md`. Use a local clone with `--from-local`. |
| `gh skill publish --dry-run` | Reports `name "deep-seek" does not match directory name "."`: its validator expects skills under `skills/<name>/` or `<name>/`, while this repository keeps `SKILL.md` at the root so a plain `git clone` into `.../deep-seek` works. Installing is unaffected. |
| Helper scripts on macOS with Python 3.14 and Python 3.9 | Automated test suite passes on both |
| Live sessions in each agent | **Not tested** — no agent CLIs were available in the build environment. Compatibility claims rest on each vendor's published skill-discovery rules and the spec. |

## Agent capability differences that affect audits

- **Script execution**: Deep Seek's scripts need a shell and Python 3.8+. Agents running in sandboxes without Python fall back to manual detection; the skill tells them to record the scripts as unavailable.
- **Network access**: `dependency-audit` calls package registries/advisory databases. Sandboxed or offline agents should use `--offline` or `--dry-run`, and record dependency auditing as limited.
- **Permission prompts**: Agents that prompt before commands (Claude Code, Codex, Copilot CLI) will surface each script run. This is expected and consistent with Deep Seek's read-only model.
- **Context size**: Deep audits on large repositories can exceed a single context window. The skill instructs agents to track coverage and report exactly what was completed. Agents with subagents can split categories across them.
- **Auto-triggering**: Agents decide when to load a skill from its `description`. If your agent does not pick it up automatically, invoke it by name or say "use the deep-seek skill".

## Platform notes

- **macOS / Linux**: scripts are executable (`./scripts/detect-stack`) or run via `python3 scripts/detect-stack`.
- **Windows**: run with `python scripts\detect-stack` (or `py scripts\detect-stack`). Shebangs are ignored on Windows; the scripts use only portable standard-library calls.
