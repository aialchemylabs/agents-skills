# Optional Colab media processing

The [official Google Colab CLI](https://github.com/googlecolab/google-colab-cli) executes code on managed CPU/GPU/TPU runtimes and retrieves artifacts. Use it only when an authorized job benefits from remote compute, such as a supported open-model media-processing workload. Hosted Veo/Nano Banana generation still goes through Flow; Colab compute units cannot be exchanged for Flow credits. Keep ordinary assembly local when sufficient.

## Install and authenticate separately from running a job

When requested, install with `uv tool install --python 3.12 google-colab-cli` (or `UV_PYTHON=3.12 uv tool install google-colab-cli`); leave unrelated system Python installations intact. Verify `colab` is on the relevant shell's PATH (or invoked by absolute path) and responds to `colab --help` via its isolated tool environment; require `python3.12` on PATH only when a separate user script calls it directly. The inspected CLI version is **0.8.0**; use its installed `--help` as the command contract, since development docs may differ.

This release's default OAuth flow prints a Google authorization link and accepts a code in the terminal. A user can run `colab usage` in an interactive SSH session, open that link on another device, and enter the code directly in the SSH terminal. No localhost tunnel is required by this flow. Never request a code in ordinary chat; use the host's secret-input mechanism if the agent is mediating it. Do not persist codes in source or logs. A locked macOS keychain can still block credential storage over SSH; report that condition and follow the CLI's supported authentication guidance rather than weakening credential protection.

In the authentication handoff, note that this release requests identity, `cloud-platform`, `colaboratory` and `drive.file` OAuth scopes; the user should review the actual Google consent screen. The grant is broader than a media-only job.

Do not initiate login or `colab usage` merely as a static installation check: it can contact Google and prompt for credentials. `colab --help` and package metadata suffice to report installation. A setup-only/no-testing request does not authorize allocating a runtime.

## Run only the authorized workload

1. Confirm account, compute entitlement, expected resource type and budget. Hardware availability and usage rates vary. `colab usage` shows balance/rate when authenticated; it does not guarantee capacity. Use a CPU if no accelerator is needed.
2. Choose a fresh session name and check it is unused before creation: in 0.8.0, reusing a name can overwrite its local record and orphan the old VM. Record ownership and the backend endpoint from `colab status -s NAME` immediately after creation, before further commands can prune local state. Always pass `-s NAME` on session operations; bare commands can select an unrelated sole session. For isolated state, use a private global `--config PATH` consistently on every command; it isolates local metadata, not the account's backend assignments. Inspect installed help before selecting hardware flags.

```sh
colab new -s media-job --gpu T4
colab status -s media-job
colab install -s media-job -r requirements.txt
colab upload -s media-job input.mp4 /content/input.mp4
colab exec -s media-job -f process.py --timeout 300
colab download -s media-job /content/done.json ./done.json
# Check this run's success manifest before downloading its media.
colab download -s media-job /content/output.mp4 ./output.mp4
colab stop -s media-job
colab sessions
```

These are a command sequence, not an exception-safe script. The calling workflow must place teardown in a `finally`/cleanup path, including on install, execution or download failure. Substitute a unique name; never stop every account session or reuse someone else's runtime implicitly. `process.py` must write `done.json` only after successful processing, with a matching run ID, output paths and checksums; use fresh per-run paths and verify that manifest rather than trusting a leftover file.

3. Account for explicit input/dependency uploads; executing a local script does not upload its adjacent files. Keep credentials, private media and logs outside the public skills repo. Mount Drive only when needed and authorized. Do not assume API credentials or paid API usage are included in compute entitlement.
4. In 0.8.0, `exec` and `run` default to a 30-second **idle** timeout. Set an explicit finite `--timeout` appropriate to the job (300 seconds above is illustrative), emit progress inside that interval, and enforce a separate overall job deadline. Timeout does not interrupt the remote kernel: reconcile the current run before re-executing. `exec` can exit zero even after a script exception; inspect error outputs and require the current run's success manifest before downloading its output. Do not infer success from exit status alone.
5. Download and validate results before normal teardown. On a transfer failure, preserve available evidence and use bounded recovery within the authorized budget; always report any missing artifact. `colab run` 0.8.0 has no artifact-retrieval step: runtime-local outputs are lost on normal teardown. Prefer the named-session path above for local media delivery.
6. Stop the owned runtime when done or failing, then verify its recorded endpoint is absent from a successful backend `colab sessions` listing. Exit zero or “Session terminated” alone is insufficient: `stop` returns successfully when the local record is missing, and `run` teardown can swallow unassign errors. If the endpoint remains, appears as an orphaned `[?]` row, or the backend check fails, report cleanup as unverified with the endpoint and continuing-cost risk. This release has no stop-by-endpoint CLI; do not guess a replacement name or issue a bare stop. Preserve the record for explicit recovery through supported account controls.
7. Record actual session/resource selection, job result, artifact paths and cleanup outcome. Report quota/capacity/authentication errors honestly and do not buy compute or retry allocations indefinitely.

The main video skill owns final media verification. Remote job success is not proof of a valid export, successful download, visual continuity or sound quality.
