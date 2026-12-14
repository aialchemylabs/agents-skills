---
name: github-pr-evidence
description: Publish reviewed screenshots or recordings for a GitHub pull request without committing media or using browser cookies. Use when attaching visual QA evidence, checking release asset links, or recovering from a partial upload. Capture and verify the actual user flow separately.
---

# GitHub PR evidence

Use a dedicated published **prerelease in the PR's base repository** as durable storage. This produces download links. If inline GitHub attachments are required, report that limitation. Never put captures on a product release or in the skills repository.

1. Confirm the intended PR URL, current full head SHA, authority to upload and edit the PR, and the approved evidence tag. If the tag is missing, check release and tag automation and obtain authorization before creating a dedicated prerelease. The helper never creates tags or releases.
2. Inspect the actual files, including metadata, video frames and audio. Remove credentials and private data. Use generic labels. For public or internal repositories, confirm that the entire audience may see the media before adding `--allow-public`. Keep originals outside source control.
3. Use Python 3.11+ and an authenticated GitHub CLI with `gh api --slurp`. The helper needs pull request read and contents write access for upload. Use the host's PR editing tool with pull request write access for the description. No browser login is needed.

Run [the helper](scripts/evidence.py) from this skill directory. Replace the fictional URL, head, tag and paths.

```sh
python3 scripts/evidence.py --head "$HEAD_SHA" --tag pr-evidence \
  https://github.com/example/widgets/pull/42 before=/tmp/before.png after=/tmp/after.png
```

Review the dry run. It checks the PR and local files. Repeat with `--upload` to check the prerelease, upload missing assets and verify GitHub's SHA-256 digests. Keep files unchanged between inspection and upload. Never pass a token as an argument. If the command fails, inspect the destination and head before retrying. Identical names are reused without overwriting or deleting assets.

4. Check that a reviewer can access the links. Insert the returned Markdown into the existing verification section, preserving other edits. Re-read the PR to verify the links and head. Describe which flows were actually exercised and any missing coverage. A successful upload proves file integrity only. Preserve evidence through review and handoff.
