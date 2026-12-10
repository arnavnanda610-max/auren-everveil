"""Run on the owner's computer with Python 3, JDK 17+ and authenticated GitHub CLI."""
import base64
import getpass
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

REPO = "arnavnanda610-max/auren-everveil"
PACKAGE = "com.everveil.auren"
ALIAS = "everveil"
FILE = ".well-known/assetlinks.json"
API = f"repos/{REPO}/contents/{FILE}"
folder = Path.home() / "Everveil-signing-backup"
store = folder / "everveil-release.p12"


def gh(*args, data=None):
    return subprocess.run(["gh", *args], input=data, stdout=subprocess.PIPE, check=True).stdout


def main():
    os.umask(0o077)
    gh("auth", "status")
    secrets = json.loads(gh("secret", "list", "--repo", REPO, "--json", "name"))
    files = json.loads(gh("api", f"repos/{REPO}/git/trees/main?recursive=1"))
    if files["truncated"]:
        sys.exit("Cannot verify the existing signing configuration.")
    has_links = any(row["path"] == FILE for row in files["tree"])
    if not store.exists() and (has_links or any(row["name"] in {
        "ANDROID_KEYSTORE_BASE64", "ANDROID_KEYSTORE_PASSWORD"} for row in secrets)):
        sys.exit("Signing already exists. Restore your encrypted backup before continuing.")
    folder.mkdir(mode=0o700, exist_ok=True)
    if subprocess.run(["git", "-C", str(folder), "rev-parse", "--git-dir"],
                      capture_output=True).returncode == 0:
        sys.exit("Move the recovery folder outside any Git working tree.")
    password = getpass.getpass("Recovery password (save it separately in your password manager): ")
    env = dict(os.environ, EVERVEIL_STORE_PASSWORD=password)
    if not store.exists():
        if len(password) < 20 or not password.isascii() or not password.isprintable():
            sys.exit("Use at least 20 printable ASCII characters for the PKCS12 password.")
        if getpass.getpass("Confirm recovery password: ") != password:
            sys.exit("Passwords differ.")
        subprocess.run(["keytool", "-genkeypair", "-storetype", "PKCS12", "-keystore", str(store),
                        "-storepass:env", "EVERVEIL_STORE_PASSWORD", "-alias", ALIAS,
                        "-keyalg", "RSA", "-keysize", "4096", "-validity", "15000",
                        "-dname", "CN=Auren Everveil Android Release"], env=env, check=True)
    # Exercise the private key from the encrypted backup before registering it.
    subprocess.run(["keytool", "-certreq", "-alias", ALIAS, "-keystore", str(store),
                    "-storepass:env", "EVERVEIL_STORE_PASSWORD"], env=env, check=True,
                   stdout=subprocess.DEVNULL)
    cert = subprocess.check_output(["keytool", "-exportcert", "-alias", ALIAS, "-keystore",
                                    str(store), "-storepass:env", "EVERVEIL_STORE_PASSWORD"], env=env)
    fingerprint = hashlib.sha256(cert).digest().hex(":").upper()
    statement = [{"relation": ["delegate_permission/common.handle_all_urls"], "target": {
        "namespace": "android_app", "package_name": PACKAGE,
        "sha256_cert_fingerprints": [fingerprint]}}]
    if has_links:
        existing = json.loads(base64.b64decode(json.loads(gh("api", API + "?ref=main"))["content"]))
        if statement[0] not in existing:
            sys.exit("The published certificate differs. Check the recovery copy before proceeding.")
    for name, value in [("ANDROID_KEYSTORE_BASE64", base64.b64encode(store.read_bytes())),
                        ("ANDROID_KEYSTORE_PASSWORD", password.encode())]:
        gh("secret", "set", name, "--repo", REPO, data=value)
    if not has_links:
        public_json = (json.dumps(statement, indent=2) + "\n").encode()
        body = {"message": "Associate the official Android release certificate", "branch": "main",
                "content": base64.b64encode(public_json).decode()}
        gh("api", "--method", "PUT", API, "--input", "-", data=json.dumps(body).encode())
    gh("workflow", "run", "android.yml", "--repo", REPO, "--ref", "main")
    print(f"Encrypted backup: {store}\nPublic certificate SHA-256: {fingerprint}")
    print("Keep a second copy of this encrypted file on your offline backup drive.")
    print(f"Release build: https://github.com/{REPO}/actions/workflows/android.yml")


if __name__ == "__main__":
    main()
