#!/usr/bin/env python3
"""Generate a local, test-only APK key. Never use or upload it as the v1 release key."""
from pathlib import Path
import os
import subprocess

root = Path(__file__).resolve().parents[1]
folder = root / ".local-signing"
folder.mkdir(exist_ok=True)
key, cert = folder / "signing-key.pem", folder / "signing-cert.pem"
if key.exists() or cert.exists():
    raise SystemExit("Signing material already exists. Refusing to overwrite it.")
subprocess.run(["openssl", "req", "-new", "-newkey", "rsa:2048", "-nodes", "-x509",
                "-sha256", "-days", "3650", "-subj", "/CN=BNBC Navigator development only",
                "-keyout", str(key), "-out", str(cert)], check=True)
os.chmod(key, 0o600)
print("Development signing material created locally. Not compatible with the v1 release signature.")
