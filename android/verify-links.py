"""Check the production HTTPS response against the APK's actual signing certificate."""
import json
import sys
from urllib.request import build_opener, HTTPRedirectHandler


class DirectOnly(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


url = "https://auren-everveil.vercel.app/.well-known/assetlinks.json"
with build_opener(DirectOnly()).open(url, timeout=15) as response:
    if response.status != 200 or response.headers.get_content_type() != "application/json":
        sys.exit("Production must serve assetlinks.json as HTTP 200 application/json.")
    entries = json.load(response)
digest = sys.argv[1].upper().replace(":", "")
for entry in entries:
    target = entry.get("target", {})
    if (target.get("namespace") == "android_app" and target.get("package_name") == "com.everveil.auren"
            and "delegate_permission/common.handle_all_urls" in entry.get("relation", [])
            and digest in [value.replace(":", "").upper() for value in target.get("sha256_cert_fingerprints", [])]):
        print("Verified live Digital Asset Links for the APK signer.")
        break
else:
    sys.exit("Live Digital Asset Links does not authorize the APK signer.")
