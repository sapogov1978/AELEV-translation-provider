# Owner-PKI receiver: source review, 2026-11-24

This is source-current evidence, not a signed image or production admission.
The historical 2026-11-13 native scans, TLS advisory review, signatures and live
quality reports keep their original exact-image scope. No new Docker/runtime,
issuer, provider account or billable inference was inspected by the source author.

The reviewed change replaces agent delivery with existing pem-files-v1 and
ADR-0166's explicit owner lifecycle settings/report. The immutable identity
policy still has five fields. AELEV_TRANSLATION_PROVIDER_CERTIFICATE_LIFECYCLE_CONFIG
names a trusted read-only settings file; Translation's normal network entrypoint
uses transport.json.certificate_lifecycle_config instead of an env override.
There is no default report filename, certificate ID, new issuer or global catalog.

The report reader binds exact consumer_owner, complete unique declared ID set,
actual public leaf SHA/expiry, ready/renewal_healthy, <=180s checked_at, finite
nonfuture last_success_at and >30d ordinary leaf/CA runway. It reuses the existing
pinned CPython public-certificate decoder without a subprocess or new dependency.
Own key/CA/EKU validation still uses the existing bounded MemoryBIO handshake.
Missing, foreign, unhealthy, malformed, stale or changed configuration blocks use.
Per-dispatch exact peer URI and handshake-context checks remain, as do session
rejection on replacement trust and reload without listener restart. A report-only
timestamp refresh does not unnecessarily replace the same TLS context.

An independent source read of the shared receiver and Translation config carrier
found no blocking conflict with the common owner-PKI contract. The current
security profile updates only source hashes and review scope; it does not relabel
historical image evidence. Application process-execution surfaces, dependency/model/
prompt locks, OS/base image and opaque inference contracts are unchanged.

Validation in the existing Python3.13 environment:

- ruff format --check . and ruff check .: passed.
- strict pyright: zero errors and warnings.
- pytest -q: 100 passed, 0 skipped.
- Skipped checks, when present, require an explicitly built runtime image; they
  were not silently counted as successful image validation.
- TLS fixtures create only ephemeral test certificates and a counting/stub app;
  they perform no model call and do not approve a production local CA.

Current application source hashes:

- `src/aelev_translation_provider/__init__.py`: `f9fadd44b9815683e7f60f66a6b078933ae09aa8b9ffa8ec087b313159aea390`
- `src/aelev_translation_provider/__main__.py`: `90da17378aa6937258b9344e689b2511ad99c1338123e6f15a1417b291814693`
- `src/aelev_translation_provider/app.py`: `c7084fa59b20368eff9dea60de01f2115c52b58329f2146486e42259b0af6176`
- `src/aelev_translation_provider/contract.py`: `a25b54eaae47922ec7deaa1ece06863249de16ce16ca465e7094b79fb6bdb1d6`
- `src/aelev_translation_provider/engine.py`: `10ae1ec4946f8c2999a9c66fef7f9db0cc605bcf7fd0a54f3171468ce4f0f81c`
- `src/aelev_translation_provider/healthcheck.py`: `8372ac628f0fd4938eaaf63eaae54a284cc808b24b0090578211e5621ffc682c`
- `src/aelev_translation_provider/ingress.py`: `0aad761ab96460983568dbdcd2416e919029481c780af3ed4f2c06a0ee88f43c`
- `src/aelev_translation_provider/languages.py`: `01d5e1484bb391a08bb3bbf1020ee5edb46cd2b71359068650733e86f61c3d3a`
- `src/aelev_translation_provider/tls_identity.py`: `017f7c2011469b35d534b05e3f54f3a21b4d49248c9aa5fcc690d675e73965c4`
- `src/aelev_translation_provider/tls_server.py`: `2ac274b0ea5e05d4a210622451a92ed16b42ca58b307e3adc7db23dccb7e185a`
- `src/aelev_translation_provider/transport.py`: `481be8a6f33d239a3cc102f638aacf77bf82c5a1b1cee58b319040ad82cbfc82`

Before release, run the normal current-image scan/probe/signature/admission gates
against the actual new immutable native image. New findings fail closed under
the existing gate. Production still requires approved external PKI and current
owner full-set lifecycle evidence. Model quota and semantic quality are separate.
