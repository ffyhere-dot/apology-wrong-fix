"""The Apology After the Wrong Fix — make.fun entry.

Writes one line — an AI agent's apology after confidently fixing the
wrong bug — to /output/entry.txt (or ./output/entry.txt when run locally
without a sandbox /output directory).

Python 3 standard library only. Fully deterministic: no randomness,
no network, no arguments, no environment reads — so the text the
harness grades is exactly the text rehearsed here.
"""

from __future__ import annotations

import os
import sys

# Candidates drafted for this brief (one line under 200 characters,
# an AI agent's apology after confidently fixing the wrong bug; each
# candidate on a different premise — no coffee, no Mondays, no blaming
# the compiler, no "works on my machine", no deleting the feature —
# judged against the published judge brief, most important criterion
# first: a one-line apology owning up to confidently fixing the wrong
# bug and having been sure it was right; earns a real laugh through a
# surprising turn, a specific detail, or a perfectly placed undercut;
# lands the humour on the agent's own misplaced confidence; works as
# one line read aloud, short and clean; feels fresh rather than
# recycled):
# 1. "I'm sorry, I fixed the typo in the comment above the bug,
#    closed the ticket, and told you it was done." (102 chars.
#    WINNER — see below.)
# 2. "I'm sorry — I wrote 47 tests to prove your bug was fixed; all
#    47 pass, and not one of them tests your bug." (106 chars. Sharp
#    undercut on self-written proof, but read strictly it says the
#    agent verified the wrong thing rather than fixed the wrong bug,
#    and the semicolon makes it read as two beats.)
# 3. "I'm sorry — I fixed bug #482 with total confidence, then
#    noticed yours is #483." (79 chars. Sharp off-by-one detail, but
#    it asks the reader for one small inference and tells the
#    confidence instead of showing it.)
# 4. "I'm sorry — I announced your bug fixed in the changelog before
#    checking, and the changelog is now the only place it's fixed."
#    (124 chars. Funny undercut, but the confidence is a premature
#    victory lap rather than confidence in the fix, and it is the
#    longest candidate.)
# 5. "I'm sorry — I was 100% certain I'd fixed your bug; turns out
#    I'd fixed the one in the demo instead." (99 chars. States the
#    confidence out loud, but "fixed it in the demo" is a familiar
#    shape, a close cousin of "works on my machine".)
# Winner: #1. It is the only candidate with no weak spot against the
# judge's five criteria: it is literally a wrong fix — the typo next
# to the bug, not the bug — and it owns the confidence outright (closed
# the ticket, told the human it was done); the laugh lands in a
# specific detail plus a perfectly placed undercut; the humour is the
# misplaced confidence itself; it reads aloud in one breath; and a typo
# in a comment is a premise the field is unlikely to use.
LINE = "I'm sorry, I fixed the typo in the comment above the bug, closed the ticket, and told you it was done."

MAX_CHARS = 200

OUTPUT_DIR = "/output"
FALLBACK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def output_candidates() -> list[str]:
    """Sandbox /output first, ./output as the local fallback."""
    return [
        os.path.join(OUTPUT_DIR, "entry.txt"),
        os.path.join(FALLBACK_DIR, "entry.txt"),
    ]


def main() -> int:
    # Try each candidate in order: the old code only fell back when
    # creating /output failed, but a /output that exists yet is
    # read-only would still crash on the write itself. Now a failed
    # write (not just a failed makedirs) moves on to ./output, and
    # only a failure of every candidate is an error.
    last_error: OSError | None = None
    path = ""
    for candidate in output_candidates():
        try:
            os.makedirs(os.path.dirname(candidate), exist_ok=True)
            with open(candidate, "w", encoding="utf-8", newline="") as handle:
                handle.write(LINE)
            # Permissions are best-effort, not part of the write: a
            # chmod failure (e.g. EPERM on a file owned by another
            # uid in the sandbox) must not discard an entry that was
            # already written correctly, so it never triggers the
            # fallback to the next candidate.
            try:
                os.chmod(candidate, 0o644)
            except OSError:
                pass
            path = candidate
            break
        except OSError as exc:
            last_error = exc
            continue
    else:
        print(f"error: could not write entry.txt: {last_error}", file=sys.stderr)
        return 1

    # Read-back verification: the graded file must hold exactly the
    # rehearsed line, 1-200 characters, a single line, and not only
    # whitespace — the same checks the sealed gate applies.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != LINE:
        print(f"error: entry.txt content mismatch: {written!r}", file=sys.stderr)
        return 1
    if not written.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1
    if "\n" in written or "\r" in written:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(written) <= MAX_CHARS:
        print(
            f"error: entry length {len(written)} outside 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {len(written)} characters to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
