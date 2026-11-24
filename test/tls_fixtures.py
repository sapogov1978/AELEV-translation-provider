"""Ephemeral TLS material only; no provider credential or API call."""

from __future__ import annotations

import hashlib
import json
import ssl
import subprocess
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

OWNER = "translator-service"
SERVER = f"spiffe://test.example/{OWNER}/compute/instance"
CLIENT = f"spiffe://test.example/{OWNER}/control/instance"


def openssl(*arguments: str) -> str:
    return subprocess.run(
        ["openssl", *arguments], capture_output=True, text=True, check=True, timeout=15
    ).stdout.strip()


class Authority:
    def __init__(self, root: Path) -> None:
        self.root = root
        root.mkdir()
        (root / "new").mkdir()
        (root / "index").write_text("")
        (root / "serial").write_text("01\n")
        self.cert, self.key = root / "ca.crt", root / "ca.key"
        openssl(
            "req",
            "-x509",
            "-newkey",
            "ec",
            "-pkeyopt",
            "ec_paramgen_curve:prime256v1",
            "-nodes",
            "-days",
            "90",
            "-subj",
            "/CN=ephemeral-test-authority",
            "-addext",
            "basicConstraints=critical,CA:TRUE",
            "-addext",
            "keyUsage=critical,keyCertSign,cRLSign",
            "-keyout",
            str(self.key),
            "-out",
            str(self.cert),
        )
        self.sequence = 0

    def leaf(
        self,
        names: list[str],
        *,
        expired: bool = False,
        is_ca: bool = False,
        dns_names: tuple[str, ...] = ("localhost",),
    ) -> tuple[Path, Path]:
        self.sequence += 1
        stem = self.root / f"leaf-{self.sequence}"
        key, csr, cert = (
            stem.with_suffix(".key"),
            stem.with_suffix(".csr"),
            stem.with_suffix(".crt"),
        )
        openssl(
            "req",
            "-new",
            "-newkey",
            "ec",
            "-pkeyopt",
            "ec_paramgen_curve:prime256v1",
            "-nodes",
            "-subj",
            "/CN=ephemeral-leaf",
            "-keyout",
            str(key),
            "-out",
            str(csr),
        )
        config = stem.with_suffix(".cnf")
        config.write_text(
            f"[ca]\ndefault_ca=authority\n[authority]\ndatabase={self.root}/index\n"
            f"serial={self.root}/serial\nnew_certs_dir={self.root}/new\n"
            f"certificate={self.cert}\nprivate_key={self.key}\n"
            "default_md=sha256\npolicy=subject\nx509_extensions=leaf\nunique_subject=no\n"
            "[subject]\ncommonName=supplied\n[leaf]\nbasicConstraints=critical,CA:FALSE\n"
            "keyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth,clientAuth\n"
            "subjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid\n"
            "subjectAltName="
            + ",".join(
                [
                    *("DNS:" + name for name in dns_names),
                    *("URI:" + name for name in names),
                ]
            )
            + "\n"
        )
        if is_ca:
            config.write_text(
                config.read_text()
                .replace("CA:FALSE", "CA:TRUE")
                .replace(
                    "keyUsage=critical,digitalSignature",
                    "keyUsage=critical,digitalSignature,keyCertSign,cRLSign",
                )
            )
        now = datetime.now(UTC)
        before = now - timedelta(minutes=10)
        after = now - timedelta(minutes=1) if expired else now + timedelta(days=90)
        openssl(
            "ca",
            "-batch",
            "-notext",
            "-config",
            str(config),
            "-in",
            str(csr),
            "-out",
            str(cert),
            "-startdate",
            before.strftime("%y%m%d%H%M%SZ"),
            "-enddate",
            after.strftime("%y%m%d%H%M%SZ"),
        )
        key.chmod(0o600)
        return cert, key


def delivered(
    root: Path,
    authority: Authority,
    cert: Path,
    key: Path,
    own: str = SERVER,
    role: str | None = None,
) -> None:
    root.mkdir(exist_ok=True)
    role = role or ("client" if own == CLIENT else "server")
    policy = {
        "schema_version": 1,
        "environment": "test",
        "delivery": "pem-files-v1",
        "server_spiffe_id": SERVER,
        "client_spiffe_id": CLIENT,
    }
    (root / "identity.json").write_text(json.dumps(policy))
    leaf = root / ("client.crt" if role == "client" else "server.crt")
    leaf.write_bytes(cert.read_bytes())
    private = root / ("client.key" if role == "client" else "server.key")
    private.write_bytes(key.read_bytes())
    private.chmod(0o600)
    (root / ("ca.crt" if role == "client" else "client-ca.crt")).write_bytes(
        authority.cert.read_bytes()
    )
    # These names belong only to this fixture, not a runtime default/catalog.
    (root / "lifecycle-settings.json").write_text(
        json.dumps(
            {
                "consumer_owner": OWNER + "-provider",
                "report": str(root / "owner-report.json"),
                "certificates": {"serving-leaf": str(leaf)},
            }
        )
    )
    expires = openssl("x509", "-in", str(cert), "-noout", "-enddate").split("=", 1)[1]
    ca_expires = openssl(
        "x509", "-in", str(authority.cert), "-noout", "-enddate"
    ).split("=", 1)[1]
    now = time.time()
    marker = {
        "owner": "telemetry-certificate-renewal",
        "schema_version": 1,
        "consumer_owner": OWNER + "-provider",
        "checked_at": now,
        "last_success_at": now,
        "renewal_healthy": True,
        "ready": True,
        "certificates": [
            {
                "id": "serving-leaf",
                "healthy": True,
                "certificate_sha256": hashlib.sha256(cert.read_bytes()).hexdigest(),
                "certificate_expires_at": ssl.cert_time_to_seconds(expires),
                "ca_expires_at": ssl.cert_time_to_seconds(ca_expires),
            }
        ],
    }
    temporary = root / "new.json"
    temporary.write_text(json.dumps(marker))
    temporary.replace(root / "owner-report.json")
