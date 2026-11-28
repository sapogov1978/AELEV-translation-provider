# ADR-0004: Owner-managed mTLS certificate lifecycle

- Status: accepted under the owner's explicit decision of2026-11-24.
- Projects DRP-ADR-0016 and the existing ADR-0166 certificate lifecycle contract.
- Scope: PEM certificate delivery and renewal. The network boundary is defined in [ADR-0005](00-PROVIDER-20261128-0005-opaque-boundary-and-transport.md).

## Decision

Use `pem-files-v1` and the existing immutable five-field identity.json policy. Keep exact owner/peer URI principals, TLS1.2+, strict CA and hostname checks, key/leaf matching, purpose/expiry checks and per-dispatch handshake-context validation. A `spiffe://` principal requires no identity agent. Server material is server.crt/server.key/client-ca.crt; client material is client.crt/client.key/ ca.crt. Mount only each role's minimal read-only directory and public trust. Issuer keys, credentials of peers and issuer state are excluded.

The existing generic mTLS transport.json gains an explicit absolute `certificate_lifecycle_config` path. This config carrier does not expose model, prompt or implementation settings. It lets the opaque recipe avoid environment, command and entrypoint overrides. A standalone owner can instead pass AELEV_TRANSLATION_PROVIDER_CERTIFICATE_LIFECYCLE_CONFIG to the receiver directly; there is no default lifecycle filename or global certificate ID. UDS historical compatibility stays independent of the network configuration.

Lifecycle settings use exactly the existing {consumer_owner,report,certificates} schema: report is absolute and certificates maps owner-declared IDs to absolute public leaf paths, including the role's own leaf. Settings bytes are immutable. The public schema1 telemetry-certificate-renewal report must match the owner, complete unique healthy ID set, actual public leaf hashes/expiry, ready and renewal_healthy. checked_at must be <=180 seconds old; last_success_at is finite and nonfuture without another180-second age condition. Leaf and CA expiry values require >30 days runway. The existing owner renewal task publishes this report after atomic leaf delivery. Missing, negative, stale, foreign or inconsistent reports block new and existing-session requests without last-good fallback.

The full-set gate reuses ADR-0166's pinned CPython decoder for public leaf expiry; no custom ASN.1 parser, library or external command is added. Own leaf/key/chain and TLS purpose verification still use public MemoryBIO TLS. Contexts reload when actual cert/key/CA bytes change, not on a timestamp-only report refresh. An old session cannot dispatch under replacement trust. Already dispatched translation retains its existing deadline.

Local/test PKI uses the existing explicit owner operator. Production needs an approved external issuer and owner lifecycle/deployment admission; this receiver does not approve local CAs, issuer keys or user LaunchAgents in production. The model/prompt/dependency locks, opaque translation contract and queue boundary are unchanged. No OAuth, new renewal mechanism or provider API call is introduced.

## Validation and release

Real TLS/opaque tests use ephemeral test keys and a stub engine, covering peer identity, key/chain/expiry, renewal, bad/foreign/stale/full-set reports, withdrawal and session trust. They do not establish live translation quality or image admission. New source needs fresh security review and an immutable rebuilt image; old signed releases and quality receipts retain their historical scope.

## References

- [Python3.13 SSL](https://docs.python.org/3.13/library/ssl.html)
- [Owner delivery](https://github.com/sapogov1978/AELEV-platform-infrastructure/blob/main/CERTIFICATE_DELIVERY.md)
- [Original mTLS decision, ADR-0003](obsolete/00-PROVIDER-20261113-0003-independent-mtls-transport.md)
