"""Prepare or upload reviewed media to an existing GitHub evidence prerelease."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def gh(*args):
    return subprocess.run(["gh", *args], check=True, stdout=subprocess.PIPE).stdout


def api(path):
    return json.loads(gh("api", "--hostname", "github.com", path))


def snapshot(item, directory, prefix):
    label, _, source = item.partition("=")
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,39}", label):
        raise ValueError("Use a lowercase label such as before or after-save")
    path = Path(source)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{label} needs a regular file")
    suffix = path.suffix.lower()
    if suffix not in {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".webp",
        ".mp4",
        ".mov",
        ".webm",
    }:
        raise ValueError(f"Unsupported media type for {label}")
    copy = directory / label
    with path.open("rb") as src, copy.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    if not copy.stat().st_size:
        raise ValueError(f"Empty capture for {label}")
    with copy.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    asset = copy.rename(directory / f"{prefix}-{label}-{digest[:16]}{suffix}")
    return label, asset, "sha256:" + digest


def publish(repo, tag, captures):
    base = f"repos/{repo}/releases"
    release = api(f"{base}/tags/{tag}")
    if release["draft"] or not release["prerelease"] or release["tag_name"] != tag:
        raise ValueError("Expected an existing, published evidence prerelease")
    endpoint = f"{base}/{release['id']}/assets?per_page=100"

    def inventory():
        pages = json.loads(
            gh("api", "--hostname", "github.com", "--paginate", "--slurp", endpoint)
        )
        return {asset["name"]: asset for page in pages for asset in page}

    existing = inventory()
    missing = [str(path) for _, path, _ in captures if path.name not in existing]
    if missing:
        gh("release", "upload", tag, *missing, "--repo", f"github.com/{repo}")
        existing = inventory()
    links = []
    for label, path, digest in captures:
        asset = existing.get(path.name, {})
        if asset.get("state") != "uploaded" or asset.get("digest") != digest:
            raise ValueError(
                f"Could not verify {path.name}. Inspect the release before retrying."
            )
        links.append(f"- [{label}]({asset['browser_download_url']})")
    return links


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pr", help="Full github.com pull request URL")
    parser.add_argument("--head", required=True, help="Expected full PR head SHA")
    parser.add_argument(
        "--tag", required=True, help="Dedicated evidence prerelease tag"
    )
    parser.add_argument(
        "--upload", action="store_true", help="Publish the reviewed files"
    )
    parser.add_argument("--allow-public", action="store_true")
    parser.add_argument("files", nargs="+", metavar="label=path")
    args = parser.parse_args()
    match = re.fullmatch(
        r"https://github\.com/([\w.-]+/[\w.-]+)/pull/([1-9]\d*)/?", args.pr
    )
    if not match or any(s in {".", ".."} for s in match[1].split("/")):
        parser.error("Expected a GitHub pull request URL")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args.tag):
        parser.error("Expected a simple tag name")
    repo, number = match.groups()
    endpoint = f"repos/{repo}/pulls/{number}"

    def check_head():
        pr = api(endpoint)
        if pr["state"] != "open" or pr["head"]["sha"] != args.head:
            raise ValueError("PR closed or head changed. Recheck the evidence.")

    check_head()
    visibility = api(f"repos/{repo}")["visibility"]
    if visibility != "private" and not args.allow_public:
        parser.error(
            "Review audience and supply --allow-public for non-private repositories"
        )
    with tempfile.TemporaryDirectory() as temp:
        prefix = f"pr-{number}-{args.head[:12]}"
        captures = [snapshot(item, Path(temp), prefix) for item in args.files]
        if not args.upload:
            print(
                f"Dry run for {repo} ({visibility}), tag {args.tag}. No writes to GitHub."
            )
            for _, path, digest in captures:
                print(path.name, digest)
            return
        links = publish(repo, args.tag, captures)
        check_head()
        print(f"### Visual evidence for `{args.head[:12]}`\n")
        print("\n".join(links))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
