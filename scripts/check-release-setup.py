"""Checks the release-please setup is consistent. Run: uv run --with pyyaml python scripts/check-release-setup.py"""
import json, pathlib, subprocess, sys, yaml

root = pathlib.Path(__file__).resolve().parent.parent
errors = []

def check(cond, msg):
    if not cond:
        errors.append(msg)

cfg = json.loads((root / "release-please-config.json").read_text())
pkg = cfg["packages"]["."]
check(pkg["release-type"] == "simple", "release-type must be simple")
check(pkg["include-component-in-tag"] is False, "tags must be vX.Y.Z")
check("README.md" in [e if isinstance(e, str) else e["path"] for e in pkg["extra-files"]], "README.md must be in extra-files")

manifest = json.loads((root / ".release-please-manifest.json").read_text())
check(set(manifest) == {"."}, "manifest must hold only the root package")
version = manifest.get(".", "")

marker = [l for l in (root / "README.md").read_text().splitlines() if "x-release-please-version" in l]
check(len(marker) == 1, "README needs exactly one version marker")
check(bool(marker) and f'% "{version}"' in marker[0], f"README version must match manifest {version}")

last_tag = subprocess.run(["git", "describe", "--tags", "--abbrev=0", "--match", "v*"], cwd=root, capture_output=True, text=True).stdout.strip()
check(last_tag == f"v{version}", f"manifest {version} must match the last release tag on this branch ({last_tag})")

wf = root / ".github/workflows"
ci = yaml.safe_load((wf / "ci.yml").read_text())
check("publish" not in ci["jobs"], "ci.yml must not publish")
check("release" not in ci[True], "ci.yml must not trigger on release")

rp = yaml.safe_load((wf / "release-please.yml").read_text())
check(set(rp["jobs"]) == {"release-please", "publish"}, "release-please.yml jobs")
check(rp["jobs"]["publish"]["needs"] == "release-please", "publish needs release-please")
check(rp[True] == {"push": {"branches": ["main"]}}, "release-please.yml runs on push to main")
check(rp["permissions"] == {"contents": "write", "pull-requests": "write"}, "release-please.yml permissions")

tag_expr = "${{ needs.release-please.outputs.tag_name }}"
rp_job = rp["jobs"]["release-please"]
check([s.get("id") for s in rp_job["steps"]] == ["release"], "release-please step id is release")
check(rp_job["outputs"] == {
    "release_created": "${{ steps.release.outputs.release_created }}",
    "tag_name": "${{ steps.release.outputs.tag_name }}",
}, "release-please job outputs release_created and tag_name")

pub = rp["jobs"]["publish"]
check(pub["if"] == "needs.release-please.outputs.release_created == 'true'", "publish gated on release_created")
checkout = next((s for s in pub["steps"] if s.get("uses", "").startswith("actions/checkout")), {})
check(checkout.get("with") == {"fetch-depth": 0, "ref": tag_expr}, "publish checks out the release tag with full history")
release = next((s for s in pub["steps"] if s.get("name") == "Release artifacts"), {})
check(release.get("run") == "sbt ci-release", "publish runs sbt ci-release")
check(release.get("env") == {
    "CI_COMMIT_TAG": tag_expr,
    "PGP_PASSPHRASE": "${{ secrets.PGP_PASSPHRASE }}",
    "PGP_SECRET": "${{ secrets.PGP_SECRET }}",
    "SONATYPE_PASSWORD": "${{ secrets.SONATYPE_PASSWORD }}",
    "SONATYPE_USERNAME": "${{ secrets.SONATYPE_USERNAME }}",
}, "sbt ci-release gets the release tag as CI_COMMIT_TAG and the signing secrets")

pt = yaml.safe_load((wf / "pr-title.yml").read_text())
check("amannn/action-semantic-pull-request" in json.dumps(pt), "pr-title uses semantic PR action")

if errors:
    print("\n".join("FAIL: " + e for e in errors)); sys.exit(1)
print("OK")
