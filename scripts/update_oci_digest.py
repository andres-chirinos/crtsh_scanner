#!/usr/bin/env python3
"""Helper to promote/add `oci-ro` resources with a real container image digest
across `.odkn/access/datasets/*.access.json` once the OCI image is published.
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

DIGEST_RE = re.compile(r"^sha256:[a-f0-9]{64}$")


def update_descriptors(access_dir: Path, digest: str, mode: str) -> int:
    if not DIGEST_RE.match(digest):
        print(f"Invalid OCI digest (expected sha256:<64 hex>): {digest}", file=sys.stderr)
        return 2

    files = sorted(access_dir.glob("*.access.json"))
    if not files:
        print(f"No .access.json files found in {access_dir}", file=sys.stderr)
        return 1

    updated = 0
    for path in files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        resources = doc.get("resources", [])
        new_resources = []
        changed = False

        for res in resources:
            if res.get("access_kind") != "cli-sandbox":
                new_resources.append(res)
                continue

            if mode == "replace":
                oci_res = copy.deepcopy(res)
                oci_res["execution_mode"] = "oci-ro"
                oci_res["container_image_digest"] = digest
                new_resources.append(oci_res)
                changed = True
            else:
                if res.get("execution_mode") == "oci-ro":
                    res["container_image_digest"] = digest
                    new_resources.append(res)
                    changed = True
                else:
                    new_resources.append(res)
                    oci_id = f"{res['id']}-oci"
                    if not any(r.get("id") == oci_id for r in resources):
                        oci_res = copy.deepcopy(res)
                        oci_res["id"] = oci_id
                        oci_res["execution_mode"] = "oci-ro"
                        oci_res["container_image_digest"] = digest
                        new_resources.append(oci_res)
                        changed = True

        if changed:
            doc["resources"] = new_resources
            path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            updated += 1

    print(f"Updated {updated} access descriptor(s) with {digest} (mode={mode}).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Update ODKN cli-sandbox descriptors with an OCI image digest.")
    parser.add_argument("--digest", required=True, help="OCI image digest (sha256:<64 lowercase hex>)")
    parser.add_argument(
        "--mode",
        choices=("add", "replace"),
        default="add",
        help="Add paired oci-ro resource(s) alongside operator-local-binary, or replace in place.",
    )
    parser.add_argument(
        "--access-dir",
        default=".odkn/access/datasets",
        help="Directory containing .access.json files (default: .odkn/access/datasets)",
    )
    args = parser.parse_args()
    return update_descriptors(Path(args.access_dir), args.digest, args.mode)


if __name__ == "__main__":
    raise SystemExit(main())
