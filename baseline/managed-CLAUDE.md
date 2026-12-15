<!-- cookbook §9.9 · enforcement appendix · status: Adopting · purpose: The rules every session on this machine reads, whatever repository it is in; installed as the managed CLAUDE.md by scaffold/enforce.sh --managed -->
# Rules that hold in every session on this machine

## Destructive operations (bought on 2026-08-20, when a script deleted the workspace)
1. Any code path that deletes must prove its target is disposable before deleting: a recursive delete asserts, in code, that its target is under /tmp or under a directory the script itself created this run. dirname() of anything is never a deletion target. If the assert cannot be written, the delete is not written.
2. Never `ignore_errors=True`, `2>/dev/null` or `|| true` on a destructive call. A deletion that cannot report what it deleted is a deletion nobody authorised.
3. A function's return contract may not silently widen: if a change makes an existing variable hold a more dangerous value, every consumer of it is in scope for review.
4. New code that deletes, moves or overwrites runs against a scratch copy first; `--dry-run` is built before the first real run.
5. Fixture-test destructive tools before first use, including the near-miss: the input that looks like a temp path and is not.
6. Everything valuable has a copy that is not on this disk.
7. The moment loss is suspected: stop. Nothing that writes; assess with read-only commands first.

## Data that may reach a model
- Our code and documents: yes. A partner's working material (specifications, templates, manuals): under the organisation's commercial plan only. A partner's business data, personal data and credentials: never, in any session, channel or corpus; the confidential store (`~/confidential-store`, and the paths in `~/.claude/confidential-paths`) is refused by hook.
- Tests may read the confidential store; the session may not. Assertions report field names and counts, never values. Work that needs eyes on a file is done on anonymised copies.
- No secret value in a tracked file, ever. Secrets live in Key Vault and are referenced by name.

## Pushing and committing
- Commit only when asked; push only on explicit instruction. A push is confirmed by the guard every time unless the session was released for it (`PUSH_OK=1`).
- A guard, or the settings that wire it, is never edited without a human confirming.
