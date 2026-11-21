# Runtime security rule correction — 2026-11-21

## Reviewed scope and rationale

Before editing, the owner history and exact published evaluator were reviewed.
The prior rule mapped `CVE-2026-76844` to `zlib1g` and justified it through the
absence of `gz*` file writes. The [official Debian record](https://security-tracker.debian.org/tracker/CVE-2026-76844)
identifies a webpack-dev-middleware path traversal. That package/identifier
mapping is stale and must not authorize a zlib finding.

The approved correction removes only that rule. An unreviewed HIGH/CRITICAL
finding with this identifier remains visible as `OPEN` and blocks the scoped
security gate, including an actual webpack finding. The independent
[zlib CVE-2026-85091](https://security-tracker.debian.org/tracker/CVE-2026-85091)
rule and all other reviewed conditions are preserved. No replacement exception,
dependency upgrade or runtime behavior change is introduced.

The whole-scope check includes the evaluator, its fail-closed tests and the
exact `gate_sources_sha256` in [runtime-profile.json](../../security/runtime-profile.json).
Only the evaluator hash is refreshed; application sources, model/prompt,
dependency locks, transport and image build inputs remain as reviewed. The
earlier [TLS review](runtime-security-20261113.md) and historical reports are
not rewritten. Forecast before editing: 25–40 minutes for three owner copies,
the regression checks and exact profile-hash verification.

## Validation and admission boundary

All 20 scoped security evaluator tests pass, including seven new regression
cases. Before the correction, the HIGH and CRITICAL stale-zlib cases both
reproduced the erroneous pass. The actual webpack cases remain blocked; the
independent zlib rule remains restricted to its existing exact package/profile.
Scoped Ruff lint/format and Pyright checks pass. The refreshed evaluator SHA-256
is `ff926352e0caeea56623b56225e882bf2c80043530131b7be315d86d02f92d29`.

Fixtures establish evaluator behavior only; they are not new image scans,
production startup observations, semantic quality or release admission.

Current raw findings, PAM completeness, CPython/bundled-Expat applicability and
actual production-entrypoint controls remain separate open gates. Old signed
image reports cannot be relabeled as evidence for this changed evaluator.
No Docker, OpenAI, credential, release, queue or `RESUME` action belongs to
this correction.
