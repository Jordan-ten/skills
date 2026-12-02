# skills

Personal Claude Code skills for the Tennaxia (traace) project, packaged as a plugin.

- Plugin: `jcontent-traace`
- Marketplace: `jordan-skills`

## Install

From the local clone:

```
/plugin marketplace add ~/code/skills
/plugin install jcontent-traace@jordan-skills
```

From GitHub, on another machine:

```
/plugin marketplace add Jordan-ten/skills
/plugin install jcontent-traace@jordan-skills
```

To use it in one project only, choose the "local" scope when you install.

Quick test, without install: `claude --plugin-dir ~/code/skills`

Update after a `git pull`: `/plugin marketplace update jordan-skills`

## Requirements

`stack` needs the `gh stack` extension and the `gh-stack` skill:

```
gh extension install github/gh-stack
gh skill install github/gh-stack gh-stack --agent claude-code --scope user
```

Without `--agent` and `--scope`, `gh` installs the skill in the current project.

## Use

A plugin skill is called with the plugin name: `/jcontent-traace:<skill>`, for example `/jcontent-traace:rebase`.
The tables below show the short name.

Skills marked **slash-only** run only when you type their command. Claude never starts them from a normal sentence.

## Workflow

Five skills with `workflow` in the name. Each one runs a fixed list of steps.

```
pitch ─issue-workflow→ issues ─feature-implementation-workflow→ pull requests ─review-workflow→ review
                                                       └─qa-workflow→ QA report
bug issue ─bug-fix-workflow→ pull request ─review-workflow→ review
```

`issue-workflow`, `feature-implementation-workflow` and `bug-fix-workflow` work in phases. At the end of each phase, Claude shows proof that it is done, then you choose: continue, redo, or stop (`issue-workflow` also offers a `/clear` to keep the context small). Each run keeps a run file (`<n>.run.md`, format in `shared/run-state.md`) with the phase and the next action. At the end of a phase, choose `Clear, then continue`: run `/clear`, then the same command resumes where it stopped. Use `--phase <name>` to restart from a given phase.

### `issue-workflow`

From a PM pitch to GitHub issues. Command: `/jcontent-traace:issue-workflow <pitch name or Notion URL>`.

1. **Analyze and scenarios**: Claude saves a local copy of the pitch, then writes the summary and the scenarios of all tasks in one go. You review the whole analysis once, at the end, by annotating the file with `/plannotator-annotate`. Your annotations trigger the corrections.
2. **Journeys and overview** (optional): validate the user journeys, then publish a page with the tasks, scenarios and journeys. You can skip this phase.
3. **Create issues**: one GitHub issue per task, then update the analysis (and the page, if phase 2 was done).

### `feature-implementation-workflow`

From a GitHub issue to pull requests. Command: `/jcontent-traace:feature-implementation-workflow <issue URL or number>`.

The issue must already be refined (see `issue-workflow`). The workflow never edits it. QA in the UI is a separate step: `qa-workflow`.

1. **Plans and split**: one plan per package (backend, frontend), and the pull requests, validated together.
2. **Implement**: code and tests, one sub-agent per pull request, atomic commits. The main session stays light.
3. **Review and verify**: one `/code-review medium` pass per pull request, then the end-to-end tests.
4. **Ship**: push and open the pull requests, after your yes.

### `bug-fix-workflow`

From a GitHub bug issue to a pull request. Command: `/jcontent-traace:bug-fix-workflow <issue URL or number>`.

1. **Reproduce**: see the bug in the local app (dev server, or a failing end-to-end test). Add a regression scenario to the issue.
2. **Diagnosis and plan**: prove the root cause, then write a minimal fix plan.
3. **Implement**: regression test red, then the fix, atomic commits, one sub-agent per pull request.
4. **Review and verify**: one `/code-review medium` pass per pull request, then the end-to-end tests. The regression test is green. QA in the UI is a separate step: `qa-workflow`.
5. **Ship**: push and open the pull request, after your yes. Offers a hotfix.

### `review-workflow`

From a PR number to a review report. Run it in the Orca "Review" workspace. No phases, no questions.

1. Read the PR.
2. Create a child workspace `review-<n>` with the PR code.
3. Start an agent that runs `/jcontent-traace:review <n>`.

The agent writes the report in `.claude/plans/review/<n>.md`. It never posts on the PR.

### `qa-workflow`

From an issue or PR number (or URL) to a QA report. Run it in the Orca "QA" workspace. No phases.

1. Find the issue and its PR. With a stack of PRs, you choose one.
2. Create a child workspace `qa-<issue>` with the PR code, and run the repo setup.
3. Copy the QA rules (and the dev email file, if the parent has it) into the child.
4. Start an agent that runs `/jcontent-traace:run-qa-scenarios <issue>`.

The agent tests the scenarios of the issue in the browser and reports in the chat. It never writes on the issue.

Requirement: the Chrome DevTools MCP server must be declared at user level, so it loads from any folder:

```
claude mcp add --scope user chrome-devtools -- npx chrome-devtools-mcp@0.13.0 --user-data-dir=.claude/chrome-profile --acceptInsecureCerts
```

The Chrome profile is `.claude/chrome-profile/`, relative to the folder where Claude starts, so each workspace has its own. Keep it out of git with a local exclude, shared by all worktrees: add `/.claude/chrome-profile/` to `<repo>/.git/info/exclude`.

## Glossary

### Pitch

| Skill | What it does | Slash-only |
|---|---|---|
| `capture-pitch` | Saves a local copy of a PM pitch from Notion. | yes |
| `analyze-pitch` | Reads a captured pitch. Writes a summary, a lexicon grounded in the code, and Given/When/Then scenarios in gherkin blocks, sorted by MoSCoW. | yes |
| `build-scenario-overview` | Builds an Artifact page with the pitch scenarios: tasks by lot and priority, GitHub tickets, and user journeys. | yes |
| `issue-workflow` | Takes a PM pitch to GitHub issues in three phases, with exit conditions and a `/clear` between heavy phases (all state is in files): capture, analyze and write the scenarios of all tasks, then you review them once by annotating the analysis; optional journeys and overview page; then create one issue per task and update the analysis (and the overview). Resumable. | yes |

### Dev

| Skill | What it does | Slash-only |
|---|---|---|
| `rebase` | Rebases the current branch on a target branch (default `main`). Fixes generated-file conflicts, applies migrations, regenerates the GraphQL schema and SDK types, checks types, runs related tests, then force-pushes. | no |
| `feature-implementation-workflow` | Takes a feature from its GitHub issue to pull requests in four phases, with exit conditions, from an issue that is already refined: write one plan per package and split into PRs, implement (one sub-agent per PR, so the main context stays small), review with `/code-review medium` (one pass) and run the e2e tests of the change, push. QA in the UI is separate (`qa-workflow`). State lives in files, so `/clear` and the same command resume. Resumable. | yes |
| `bug-fix-workflow` | Takes a bug from its GitHub issue to a pull request in five phases, with exit conditions: reproduce it locally (dev server or red e2e) and add a regression scenario to the issue, prove the root cause and write a minimal fix plan, implement (regression test red before the fix, one sub-agent per PR), review with `/code-review medium` (one pass) and run the e2e tests (regression test green), push and offer a hotfix. QA in the UI is separate (`qa-workflow`). State lives in files, so `/clear` and the same command resume. Shares sub-agent rules and plan template with `feature-implementation-workflow`. | yes |
| `write-implementation-plan` | Writes the plan of one package (backend or frontend) from an issue or a free description. Defines observable success criteria, explores the code first, plans a vertical slice first, gives a proof for each step, adds a pre-mortem, and checks the plan is consistent. Writes no code. Phase 2 of `feature-implementation-workflow` is built on it. | yes |
| `stack` | Splits a validated plan into a stack of pull requests, one per layer. Then manages the stack: status, review fixes, rebase, sync. | no |
| `create-local-data` | Creates records in the local app through the GraphQL API with an offline-auth token. Used to see a screen, reproduce a bug, or prepare a demo. | no |
| `launch` | Starts the backend in dev or test. Checks Docker, runs PostgreSQL and ClickHouse migrations, starts NestJS in watch mode, and waits until it is healthy. | no |
| `hotfix` | Creates hotfix PRs for demo and/or production, or a revert PR for `main`, from a branch or a commit. Infers the issue number from the branch name. | no |

### QA

| Skill | What it does | Slash-only |
|---|---|---|
| `run-qa-scenarios` | Tests a GitHub issue against its own scenarios in the local app, with the Chrome DevTools MCP. Gives one verdict per scenario. Read-only. | no |
| `qa-workflow` | Run from the Orca "QA" workspace with an issue or PR number or URL. Finds the issue and its PR, creates a child Orca workspace on the PR code, drops the QA rules in it, and starts `run-qa-scenarios`. | no |

### Review

| Skill | What it does | Slash-only |
|---|---|---|
| `review` | Prepares the review of a colleague's pull request. Runs `/code-review`, the coding-style checklists, the ticket check and the CI status. Writes one report: what the agent checked, and what a human must still check. | no |
| `review-fix` | Handles the review comments of a pull request. Checks each comment is right, groups them by family, fixes the ones that need no decision, and asks you the others one by one with options. Skips wrong comments and says why. | yes |
| `review-workflow` | Run from the Orca "Review" workspace with a PR number or URL. Creates a child Orca workspace on the PR code, drops the review rules in it, and starts the triage agent. | no |

### Deployment

| Skill | What it does | Slash-only |
|---|---|---|
| `deployment-instructions` | Step-by-step instructions to deploy `main` to production or demo. | yes |

### Maintenance

| Skill | What it does | Slash-only |
|---|---|---|
| `cleanup-worktrees` | Audits the Orca workspaces (`review-<n>`, `qa-<n>`, features). Sorts each one: `safe` (PR merged, nothing to lose), `review`, `wip` (uncommitted or unpushed work), `keep` (pinned, active, parent). Runs a read-only script, then removes only what you confirm, with `orca worktree rm`. Keeps the branches. Reports disk space before and after. | yes |
| `audit-skills` | Checks the skills of this repo against the current Claude Code docs and release notes. Runs a script for the mechanical rules, reports the gaps, and applies the fixes you choose. | yes |

## Add a skill

1. Create `skills/<name>/SKILL.md` with `name` and `description` in the front matter.
2. Add a line to the glossary above.
3. Commit and push. On each machine, run `/plugin marketplace update jordan-skills`.

## Naming

- Lowercase letters, digits and hyphens. Maximum 64 characters.
- `name` is the same as the folder name.
- Start with a verb, then the object: `rebase`, `capture-pitch`, `run-qa-scenarios`.
- No `tnx-` prefix. The plugin name already gives the namespace.
- No vague names like `helper` or `utils`.
- The `description` says what the skill does and when to use it. Claude reads it to choose the skill.
