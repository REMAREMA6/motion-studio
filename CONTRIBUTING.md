# Contributing and Repository Working Procedure

This document defines the mandatory procedure for all work in this repository. It applies to feature work, bug fixes, maintenance, documentation, scripts, and other project tasks.

## 1. Track every task with a GitHub issue

- Create or identify a GitHub issue before starting a task. The issue is the task record and source of truth for its scope and progress.
- Record the requested outcome, relevant context, and acceptance criteria in the issue.
- Keep the issue updated as work progresses. Record what was done, important decisions, files or areas changed, checks performed, and any blockers.
- Keep the issue open while work is in progress.
- When implementation is complete, report the result and ask the repository owner to review it.
- **Do not close the issue merely because implementation or tests are complete.** The repository owner must check the result and confirm that it satisfies the request. Close the issue only after that confirmation.
- If the owner requests changes, continue working under the same issue, update its progress, and request another review.

## 2. Work in the designated project workspace

- Do project work in the designated workspace, not in an unrelated or temporary location.
- For ChatGPT-assisted work, use the relevant folder in the ChatGPT Library (for example, `/ChatGPT Workspace`) for project documents and working materials, and use this GitHub repository for version-controlled project files.
- Keep deliverables and supporting materials in the appropriate project workspace or repository so the owner can find and review them.
- Do not scatter project artifacts across unrelated locations. If a task requires a different workspace, document where its outputs are kept in the issue.

## 3. Preserve scripts and project materials

- Do not delete scripts, workflows, configuration, assets, source files, data, documentation, or other materials used by the project as part of routine changes.
- Existing materials may be relied on by other workflows or future work even when their purpose is not immediately obvious.
- Prefer modifying or extending existing files over replacing or removing them.
- If something appears obsolete or unused, leave it in place and explain the concern in the issue.
- Remove or rename project materials only when the repository owner explicitly authorizes that specific change.
- Avoid destructive cleanup and preserve history.

## 4. Use GitHub Actions for execution

- GitHub Actions is the execution environment for project scripts, builds, tests, rendering, media processing, automation, and other runnable tasks.
- Add to or reuse repository workflows as appropriate; do not run project execution or processing in an unrelated local or assistant-side environment.
- Keep the scripts and configuration required by workflows in the repository or designated project workspace.
- Inspect workflow runs and their logs. Record the run result and any relevant artifact links in the associated GitHub issue.
- A successful workflow run is evidence of execution, but it does not replace the repository owner's review and approval.

## 5. Completion and handoff

A task is ready for owner review when the requested work is implemented, relevant GitHub Actions runs have been inspected, and the issue contains a clear progress and results summary.

The handoff must identify:
- What was changed and where it is stored.
- Which scripts, workflows, or other project materials were used or added.
- Which GitHub Actions workflows were run and whether they passed.
- Any generated artifacts and where to find them.
- Known limitations or outstanding work.

Leave the issue open and wait for the repository owner's confirmation. Only then close it.
