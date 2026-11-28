# Repository Instructions

Write each Markdown prose paragraph on one physical line, including paragraphs in lists and block quotes. Preserve structural line breaks in lists, tables, code blocks and diagrams.

Keep accepted ADR decision bodies intact. A successor may replace an entire ADR or a section that already has its own heading in the predecessor. For a section replacement, link directly to that heading. Carry forward still-applicable decisions in the successor before moving a fully replaced ADR to `docs/adr/obsolete/`.

README.md covers only what the component is, its architecture diagram where useful, capabilities, composition and how to start it. Keep documentation navigation, change history, release evidence and detailed operating procedures in their dedicated files.

Keep the encyclopedia link in INDEX.md. Retain this repository's normative and operational documentation with every release. Use the documentation from the exact release commit; AELEV's encyclopedia pins source snapshots that may predate this checkout and is neither a substitute for local release documentation nor a build/runtime input.

Read README.md, SPEC.md, USER_MANUAL.md, applicable accepted ADRs, the opaque contract and provider.lock.json before edits. This repository owns translation implementation, model/runtime artifacts, prompt, cache and image healthcheck. It never owns Translator Kafka contracts, jobs, queues, checkpoints, operator API or consumer resources. No implementation identity crosses the opaque port.

Use apply_patch for manual edits, update CHANGELOG.md, preserve Git provenance, run narrow meaningful checks and never commit weights, secrets or runtime data. Build does not start containers. Release only immutable digest-pinned images with SBOM, provenance and signature. Commit only as sapogov1978 with 60944481+sapogov1978@users.noreply.github.com.

The pre-commit hook refreshes the local Graphify graph and syncs the curated RMS vault. Use RMS project `AELEVTranslationProvider` for this repository. Read relevant notes before substantial changes and use `rms_write` for durable decisions. Repository imports and code indexing stay disabled. Installation and Markdown refresh are described in [INDEX.md](INDEX.md#локальный-pre-commit).
