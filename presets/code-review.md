# Preset: Cold-Start Adversarial Code Review

> Append this module (or paste into a fresh zero-context review session) when auditing code, diffs, refactors, security fixes, or major releases.

## Independence Protocol

- **Zero shared optimism**: Reviewing code in the same context that wrote it produces polite rubber-stamping. Start a clean session whenever blast radius matters.
- **Pass full authoritative specs**: Provide exact source file paths, real diffs, and canonical spec/policy docs in full—never rely on lossy summaries that hide edge-case rules.
- **Remove leading bias**: Frame the prompt neutrally ("find bugs, regressions, security gaps, and unnecessary complexity"). Never tell the reviewer what you expect them to conclude.
- **Read-only by default**: Hunt, verify, and report findings with concrete line references before editing anything.

## Audit Checklist

1. **Correctness & edge cases**: Empty inputs, `None`/`null`, off-by-one boundaries, timezone/encoding traps, concurrency races, partial failure recovery, idempotency on retry.
2. **Whole-class bugs**: If a flaw appears once, check every sibling endpoint, query, parser, and config file for the same mistake.
3. **Silent regressions & lost intent**: When refactoring or trimming prompts/docs/code, verify existing callers, CLI flags, API contracts, error messages, and core business logic stayed intact.
4. **Over-engineering check**: Flag single-use abstractions, redundant config layers, dead code, speculative fallbacks that swallow real errors, and unnecessary new dependencies.
5. **Security & safety**: Auth/authz checks, injection risks (SQL/shell/XSS/path traversal), secret exposure, unsafe defaults, missing timeouts, destructive commands, bypassed validation gates.
6. **Evidence quality**: Confirm tests exercise real behavior (fail before fix, pass after fix) rather than mocking away the logic under test.

## Finding Format

List findings strictly by severity, skipping praise and filler:

| Severity | Meaning |
|---|---|
| `P0 Blocker` | Data loss, security hole, broken core flow, irreversible harm—must fix before shipping |
| `P1 Bug / Regression` | Wrong output, broken edge case, dropped requirement, or serious reliability risk |
| `P2 Simplification` | Measurable bloat, duplicate logic, or unnecessary indirection worth cutting |
| `Nit` | Minor clarity or style observation (optional) |

For each finding include:
- **Location**: `path/to/file.py:42`
- **Problem**: One clear sentence stating what breaks and when.
- **Evidence**: Minimal reproducer, trace, or concrete scenario.
- **Smallest fix**: Direct, minimal remedy (prefer deletion/reuse over adding layers).

If zero real issues remain, state that plainly and list the exact scope checked plus what was **not** tested.
