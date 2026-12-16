#!/usr/bin/env python3
"""One-time, owner-authorized live GitHub adopter for A.R.C.H v0.0.1.7."""
from __future__ import annotations
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

TARGET = "vixttha/Meta-Prompt-Library"
TARGET_ID = 1496287856
SOURCE = "vixttha/A.R.C.H-Active-Retired-Continuous-History"
SOURCE_SHA = "bb83501c4519a69084a02c4f88edb57e5949c197"
RIGHTS_REFERENCE = "https://github.com/vixttha/Meta-Prompt-Library/issues/3#issuecomment-7783775187"
ACTOR = "repository_owner"
AUTHORIZATION = (
    "Owner-authorized reproduction and necessary adaptation of the exact A.R.C.H "
    "v0.0.1.7 15-file consumer package in the public Meta-Prompt-Library A.R.C.H "
    "branch, followed by one complete manual observation and verification. "
    "Preserve all pre-existing refs; no main change, schedule, automatic membership, "
    "lifecycle classification, deletion, force update, merge, or release."
)
ZERO = "0" * 40
TOKEN = os.environ["GITHUB_TOKEN"]
RUNNER_SHA = os.environ["GITHUB_SHA"]
RUNNER_BRANCH = "maintenance/arch-adoption-runner"
EXPECTED_EXISTING = {
    "Provenistem": "00697bffeb65060b8802acedf007ac2215dde837",
    "development/g1-foundation": "59bfe953ef48aa89f2cffcf3fbd0b388e25b8084",
    "main": "159f18e9b8783f5f09e12652172fad5820460c37",
    "planning/g2-core-library-content": "597691d213bce6530cea650d06441778ca21444e",
}

def utc_now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="microseconds")

def api_request(url, method="GET", payload=None):
    if url.startswith("/"):
        url = "https://api.github.com" + url
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Authorization", "Bearer " + TOKEN)
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data is not None:
        request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            raw = response.read()
            parsed = json.loads(raw.decode("utf-8")) if raw else None
            return parsed, response.headers
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:1200]
        raise RuntimeError(f"GitHub API {method} {url} returned {error.code}: {detail}") from None

def list_branches():
    refs = {}
    pages = 0
    page = 1
    while True:
        data, headers = api_request(f"/repos/{TARGET}/branches?per_page=100&page={page}")
        pages += 1
        if not isinstance(data, list):
            raise RuntimeError("GitHub branch inventory response was not a list")
        for item in data:
            name = item["name"]
            sha = item["commit"]["sha"]
            if name in refs or not re.fullmatch(r"[0-9a-f]{40}", sha):
                raise RuntimeError("Duplicate or malformed branch inventory entry")
            refs[name] = sha
        if 'rel="next"' not in headers.get("Link", ""):
            break
        page += 1
        if page > 100:
            raise RuntimeError("Branch inventory pagination limit reached")
    return refs, pages

def graphql_update_ref(node_id, name, before, after):
    query = (
        "mutation($input: UpdateRefsInput!) { "
        "updateRefs(input: $input) { clientMutationId } }"
    )
    payload = {
        "query": query,
        "variables": {
            "input": {
                "repositoryId": node_id,
                "refUpdates": [{
                    "name": "refs/heads/" + name,
                    "beforeOid": before,
                    "afterOid": after,
                    "force": False,
                }],
            }
        },
    }
    result, _ = api_request("https://api.github.com/graphql", "POST", payload)
    if result.get("errors") or not result.get("data", {}).get("updateRefs"):
        raise RuntimeError("Atomic non-force GitHub ref update was not confirmed")

def git(args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()

def verify_remote_commit(core, sha, expected_parent, local_files):
    commit, _ = api_request(f"/repos/{TARGET}/git/commits/{sha}")
    parents = [item["sha"] for item in commit.get("parents", [])]
    if parents != [expected_parent]:
        raise RuntimeError(f"Unexpected commit ancestry for {sha}: {parents}")
    tree, _ = api_request(f"/repos/{TARGET}/git/trees/{commit['tree']['sha']}?recursive=1")
    if tree.get("truncated") is not False:
        raise RuntimeError("Remote tree was truncated; complete verification unavailable")
    remote = {}
    for item in tree["tree"]:
        if item["type"] == "tree":
            if item["mode"] != "040000":
                raise RuntimeError("Unsupported remote directory mode: " + str(item.get("path")))
            continue
        if item["type"] != "blob" or item["mode"] != "100644":
            raise RuntimeError("Unsupported remote file entry: " + str(item.get("path")))
        remote[item["path"]] = item["sha"]
    expected = {path: core.git_blob_sha(content) for path, content in local_files.items()}
    if remote != expected:
        missing = sorted(set(expected) - set(remote))
        extra = sorted(set(remote) - set(expected))
        changed = sorted(path for path in set(remote) & set(expected) if remote[path] != expected[path])
        raise RuntimeError(f"Remote tree mismatch; missing={missing}, extra={extra}, changed={changed}")
    return commit["tree"]["sha"]

def publish_candidate(core, store, local_candidate, parent, old_remote_oid, node_id, message):
    files = store.tree(local_candidate)
    parent_files = store.tree(parent)
    deleted = sorted(set(parent_files) - set(files))
    if deleted and parent != EXPECTED_EXISTING["main"]:
        raise RuntimeError("Non-bootstrap candidate unexpectedly deletes existing files")
    base_tree = None if deleted else store.git("rev-parse", parent + "^{tree}").decode("ascii").strip()
    changed_paths = sorted(files) if deleted else sorted(
        path for path in files if parent_files.get(path) != files[path]
    )
    entries = []
    for path in changed_paths:
        blob, _ = api_request(
            f"/repos/{TARGET}/git/blobs",
            "POST",
            {"content": files[path], "encoding": "utf-8"},
        )
        expected_blob = core.git_blob_sha(files[path])
        if blob.get("sha") != expected_blob:
            raise RuntimeError("GitHub blob readback mismatch: " + path)
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": expected_blob})
    if not entries:
        raise RuntimeError("Candidate has no tree changes")
    tree_payload = {"tree": entries}
    if base_tree is not None:
        tree_payload["base_tree"] = base_tree
    tree, _ = api_request(
        f"/repos/{TARGET}/git/trees",
        "POST",
        tree_payload,
    )
    local_tree = store.git("rev-parse", local_candidate + "^{tree}").decode("ascii").strip()
    if tree.get("sha") != local_tree:
        raise RuntimeError("GitHub-created tree differs from exact locally verified candidate")
    stamp = utc_now()
    identity = {"name": "A.R.C.H", "email": "arch@example.invalid", "date": stamp}
    commit, _ = api_request(
        f"/repos/{TARGET}/git/commits",
        "POST",
        {
            "message": message,
            "tree": tree["sha"],
            "parents": [parent],
            "author": identity,
            "committer": identity,
        },
    )
    remote_sha = commit["sha"]
    verify_remote_commit(core, remote_sha, parent, files)
    graphql_update_ref(node_id, "A.R.C.H", old_remote_oid, remote_sha)

    # Fetch the published commit object before replacing the local ref with its
    # GitHub-generated SHA; this changes only the isolated local bare clone.
    store.git("fetch", "origin", "refs/heads/A.R.C.H:refs/arch-adoption/remote-readback")
    fetched = store.git("rev-parse", "refs/arch-adoption/remote-readback").decode("ascii").strip()
    if fetched != remote_sha:
        raise RuntimeError("Fetched remote branch does not match the published commit")
    store.git("update-ref", "refs/heads/A.R.C.H", remote_sha, local_candidate)
    store.git("update-ref", "-d", "refs/arch-adoption/remote-readback", remote_sha)
    if store.head() != remote_sha:
        raise RuntimeError("Local branch did not reconcile to exact GitHub commit")
    return remote_sha, tree["sha"]

def main():
    repo_meta, _ = api_request(f"/repos/{TARGET}")
    if repo_meta["id"] != TARGET_ID or repo_meta["default_branch"] != "main":
        raise RuntimeError("Target repository identity/default-branch mismatch")
    node_id = repo_meta["node_id"]

    remote_before, pages_before = list_branches()
    expected_before = dict(EXPECTED_EXISTING)
    expected_before[RUNNER_BRANCH] = RUNNER_SHA
    if remote_before != expected_before:
        raise RuntimeError(
            "Target inventory changed since preflight; no installation performed. "
            f"Expected {expected_before}, observed {remote_before}"
        )
    if pages_before != 1:
        raise RuntimeError("Unexpected pre-install branch pagination")

    source_root = (Path.cwd().parent / "source").resolve()
    source_head = git(["git", "rev-parse", "HEAD"], cwd=source_root)
    if source_head != SOURCE_SHA:
        raise RuntimeError("Source checkout does not match the pinned A.R.C.H commit")
    sys.path.insert(0, str(source_root / "distribution" / "tools"))
    import arch_core as core
    import arch_storage as storage

    package = {}
    blobs = {}
    for path in sorted(core.PACKAGE_PATHS):
        if path == "LICENSE":
            source_path = source_root / "LICENSE"
            source_blob_path = "LICENSE"
        else:
            source_path = source_root / "distribution" / path
            source_blob_path = "distribution/" + path
        if not source_path.is_file():
            raise RuntimeError("Pinned consumer package file is missing: " + path)
        content = source_path.read_text(encoding="utf-8")
        blob = git(["git", "rev-parse", f"{SOURCE_SHA}:{source_blob_path}"], cwd=source_root)
        if core.git_blob_sha(content) != blob:
            raise RuntimeError("Pinned source blob mismatch: " + path)
        package[path] = content
        blobs[path] = blob
    if len(package) != 15 or set(package) != set(core.PACKAGE_PATHS):
        raise RuntimeError("Consumer package allowlist is not exactly 15 files")

    with tempfile.TemporaryDirectory(prefix="arch-consumer-") as temp:
        bare_path = Path(temp) / "target.git"
        subprocess.run(
            ["git", "clone", "--bare", f"https://github.com/{TARGET}.git", str(bare_path)],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        store = storage.BareGitStore(bare_path)
        before = storage.inventory_heads(store)
        if before != {"default_branch": "main", "refs": expected_before}:
            raise RuntimeError("Bare Git inventory differs from complete GitHub API inventory")

        package_digest = storage.verify_distribution(package, blobs, SOURCE_SHA)
        install_recorded_at = utc_now()

        def install_verifier(request):
            if (
                request.get("operation") != "install"
                or request.get("repository") != TARGET
                or request.get("provider_id") != TARGET_ID
                or request.get("actor") != ACTOR
                or request.get("authorization") != AUTHORIZATION
                or request.get("source_repository") != SOURCE
                or request.get("source_revision") != SOURCE_SHA
                or request.get("package_digest") != package_digest
                or request.get("expected_head") != EXPECTED_EXISTING["main"]
                or request.get("inventory_digest") != core.library_digest(before)
                or request.get("recorded_at") != install_recorded_at
            ):
                raise RuntimeError("Owner authorization request did not match the exact install scope")
            return {"request": request, "allowed": True, "reference": RIGHTS_REFERENCE}

        installed = storage.install_consumer(
            store, provider_id=TARGET_ID, repository=TARGET,
            expected_default_head=EXPECTED_EXISTING["main"], expected_inventory=before,
            source_revision=SOURCE_SHA, package=package, blobs=blobs,
            actor=ACTOR, authorization=AUTHORIZATION, rights_reference=RIGHTS_REFERENCE,
            recorded_at=install_recorded_at, verifier=install_verifier,
        )
        if installed.get("status") != "bootstrap_verified" or not installed.get("observation_required"):
            raise RuntimeError("A.R.C.H bootstrap did not reach its verified state")
        local_bootstrap = installed["candidate"]
        if store.head() != local_bootstrap:
            raise RuntimeError("Local bootstrap readback mismatch")

        current_refs, _ = list_branches()
        if current_refs != expected_before:
            raise RuntimeError("Target refs drifted before canonical branch creation")
        bootstrap, bootstrap_tree = publish_candidate(
            core, store, local_bootstrap, EXPECTED_EXISTING["main"], ZERO,
            node_id, "Install A.R.C.H v0.0.1.7 consumer package",
        )

        expected_after_install = {**expected_before, "A.R.C.H": bootstrap}
        remote_after_install, _ = list_branches()
        if remote_after_install != expected_after_install:
            raise RuntimeError("Remote ref readback after installation is unresolved")
        if storage.inventory_heads(store) != {"default_branch": "main", "refs": expected_after_install}:
            raise RuntimeError("Local/remote branch inventory mismatch after installation")
        bootstrap_files = store.tree(bootstrap)
        verify_remote_commit(core, bootstrap, EXPECTED_EXISTING["main"], bootstrap_files)

        observation_started = utc_now()
        observed_refs, observation_pages = list_branches()
        if observed_refs != expected_after_install:
            raise RuntimeError("Live branch inventory changed before observation")
        observation_completed = utc_now()
        observation_recorded_at = utc_now()
        snapshot = core.observation_provenance(
            source="github:rest", refs=observed_refs, pages=observation_pages,
            coverage="complete", limitations=[], started_at=observation_started,
            completed_at=observation_completed, permission_scope="authorized_visible",
            reference=(
                f"GitHub REST GET /repos/{TARGET}/branches?per_page=100; "
                f"all Link pages followed; repository ID {TARGET_ID}"
            ),
            activity_coverage="not_requested",
        )

        def manual_observation_verifier(request):
            if (
                request.get("operation") != "manual_observation"
                or request.get("required_role") != "Operator"
                or request.get("repository") != TARGET
                or request.get("provider_id") != TARGET_ID
                or request.get("actor") != ACTOR
                or request.get("authorization") != AUTHORIZATION
                or request.get("expected_head") != bootstrap
                or request.get("expected_tip") != bootstrap
                or not str(request.get("branch_id", "")).startswith("br_")
                or request.get("recorded_at") != observation_recorded_at
            ):
                raise RuntimeError("Owner authorization request did not match the exact observation scope")
            return {"request": request, "allowed": True, "reference": RIGHTS_REFERENCE}

        observed = storage.refresh_observation(
            store, expected_head=bootstrap, provider_id=TARGET_ID, repository=TARGET,
            snapshot=snapshot, recorded_at=observation_recorded_at,
            authorization=AUTHORIZATION, actor=ACTOR, verifier=manual_observation_verifier,
        )
        if observed.get("status") != "verified":
            raise RuntimeError("Complete manual observation was not verified")
        local_observation = observed["candidate"]
        if store.head() != local_observation:
            raise RuntimeError("Local observation commit readback mismatch")

        remote_before_observation_update, _ = list_branches()
        if remote_before_observation_update != expected_after_install:
            raise RuntimeError("Remote inventory drifted before observation publication")
        final_head, observation_tree = publish_candidate(
            core, store, local_observation, bootstrap, bootstrap,
            node_id, "Record complete manual A.R.C.H branch observation",
        )

        expected_final = {**expected_after_install, "A.R.C.H": final_head}
        remote_final, final_pages = list_branches()
        local_final = storage.inventory_heads(store)
        if remote_final != expected_final or local_final != {
            "default_branch": "main", "refs": expected_final
        }:
            raise RuntimeError("Final GitHub/local inventory readback mismatch")

        final_files = store.tree(final_head)
        verify_remote_commit(core, final_head, bootstrap, final_files)
        verified = storage.verify_consumer(
            store, provider_id=TARGET_ID, repository=TARGET, expected_head=final_head,
            expected_inventory=local_final, source_revision=SOURCE_SHA,
            package=package, blobs=blobs, as_of=utc_now(),
        )
        if verified.get("status") != "verified":
            raise RuntimeError("Installed package/views did not pass the independent verifier")
        if verified["library"].get("integrity") != "valid":
            raise RuntimeError("Repository Branch Library projection integrity failed")
        if verified["workspace"].get("integrity") != "valid":
            raise RuntimeError("Workspace Branch Coordination projection integrity failed")
        if verified.get("observation_required") is not False:
            raise RuntimeError("Fresh complete observation is still required")
        if verified["operational_health"]["inventory_drift"]["status"] != "matches_last_complete":
            raise RuntimeError("Operational inventory drift check did not match")

        state = storage.load_tree(final_files)
        branch_records = core.entries(state, "branches/records/")
        events = core.entries(state, "history/events/")
        observations = core.entries(state, "observations/runs/")
        if len(branch_records) != len(expected_final) or len(events) != len(expected_final) or len(observations) != 1:
            raise RuntimeError("Unexpected canonical record counts")
        if (
            core.entries(state, "workspace/memberships/")
            or core.entries(state, "workspace/scopes/")
            or core.entries(state, "reports/proposals/")
            or core.entries(state, "operations/requests/")
            or core.entries(state, "operations/receipts/")
        ):
            raise RuntimeError("Unexpected membership, scope, report, or operation records")
        fields = (
            "purpose", "disposition", "historical_role", "activity",
            "completion", "integration", "restrictions",
        )
        if any(record.get(field) != "Unknown" for _, record in branch_records for field in fields):
            raise RuntimeError("An unapproved branch classification was introduced")
        policy = state["config/policy.json"]
        if (
            policy.get("observation_mode") != "manual"
            or policy.get("branch_deletion") is not False
            or policy.get("provider_writes") is not False
            or policy.get("automatic_membership") is not False
            or policy.get("configuration") is not None
        ):
            raise RuntimeError("Manual Option C policy changed unexpectedly")
        if state["manifest.json"]["source_revision"] != SOURCE_SHA:
            raise RuntimeError("Installed manifest does not pin the approved source revision")

        package_paths = set(core.PACKAGE_PATHS)
        view_paths = set(storage.VIEW_PATHS)
        if not package_paths.issubset(final_files) or not view_paths.issubset(final_files):
            raise RuntimeError("Installed package or derived views are incomplete")
        if any(path.startswith(".github/") for path in final_files):
            raise RuntimeError("Temporary runner workflow leaked into the A.R.C.H consumer branch")

        summary = {
            "status": "PASS",
            "target": TARGET,
            "target_repository_id": TARGET_ID,
            "source_repository": SOURCE,
            "source_revision": SOURCE_SHA,
            "source_version": "v0.0.1.7",
            "rights_reference": RIGHTS_REFERENCE,
            "bootstrap_commit": bootstrap,
            "bootstrap_parent": EXPECTED_EXISTING["main"],
            "bootstrap_remote_tree": bootstrap_tree,
            "final_arch_head": final_head,
            "observation_parent": bootstrap,
            "observation_remote_tree": observation_tree,
            "final_branch_count": len(expected_final),
            "branch_names": sorted(expected_final),
            "complete_observation_pages": observation_pages,
            "final_inventory_pages": final_pages,
            "branch_record_count": len(branch_records),
            "discovery_event_count": len(events),
            "observation_count": len(observations),
            "workspace_memberships": 0,
            "workspace_scopes": 0,
            "report_records": 0,
            "operation_requests": 0,
            "operation_receipts": 0,
            "package_file_count": len(package_paths),
            "derived_view_file_count": len(view_paths),
            "library_integrity": verified["library"]["integrity"],
            "workspace_integrity": verified["workspace"]["integrity"],
            "coverage": verified["library"]["coverage"],
            "freshness": verified["library"]["freshness"],
            "inventory_drift": verified["operational_health"]["inventory_drift"]["status"],
            "policy": policy,
            "main_unchanged": remote_final["main"] == EXPECTED_EXISTING["main"],
            "existing_refs_preserved": all(remote_final[name] == sha for name, sha in expected_before.items()),
            "no_merge": True,
            "no_release": True,
            "no_scheduler": True,
            "no_automatic_membership": True,
            "no_lifecycle_classification": True,
            "runner_branch_retained_as_unknown": RUNNER_BRANCH in expected_final,
        }
        rendered = json.dumps(summary, indent=2, sort_keys=True)
        print(rendered)
        summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as stream:
                stream.write("# A.R.C.H v0.0.1.7 controlled adoption\n\n")
                stream.write("Result: PASS\n\n")
                stream.write(rendered + "\n")

if __name__ == "__main__":
    main()
