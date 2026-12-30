# Generate footage through Google Flow

Use this path when the user wants generated footage or supporting images through their Google Flow subscription. gflow-cli is an independent browser-automation project, not an official Google API. It needs a signed-in, visible Chrome session and can stop when Google's interface, account cohort or authentication changes. Respect host browser restrictions; installing a CLI does not authorize bypassing them.

Google's terms apply to the automated account; upstream acknowledges account risk and cannot guarantee uninterrupted access. Include that limitation in a setup handoff.

## Establish capability and scope

The reference package is [ffroliva/gflow-cli](https://github.com/ffroliva/gflow-cli), distributed as `gflow-cli` on PyPI. The commands below target **0.107.0**; inspect installed help and schemas before use. Do not silently upgrade a pinned environment. This reference records interface research and is not a claim that a particular account passed a live workflow test.

When installation is authorized, an isolated setup is:

```sh
uv tool install --python 3.12 'gflow-cli==0.107.0'
```

Ensure real Google Chrome is available and follow the pinned release's Playwright dependency instructions. `gflow auth login --browser chrome` is an interactive sign-in; SSH by itself does not provide the required browser interaction. Leave authentication pending when no permitted interactive access exists. Never copy another application's cookies or put browser profiles, credentials or private prompts in a public skill package.

An MCP host, such as Antigravity, can connect to a local stdio server with command `gflow` and arguments `mcp run`. Prefer an absolute installed executable path. Keep the host's MCP configuration outside this skill. Set `GFLOW_CLI_OUTPUT_DIR` to the user's media directory; MCP output paths must resolve inside it. Configure an appropriate long-running tool timeout. `gflow mcp run --no-spend` hides image generation as well as video generation, so it is for discovery/read-only use, not a free-image production mode.

Disclose the pinned release's [telemetry behavior](https://github.com/ffroliva/gflow-cli/blob/v0.107.0/docs/TELEMETRY.md): weekly aggregate uploads are enabled by default outside the EU/EEA after an interactive notice and other eligibility conditions. `gflow telemetry off` disables counting and uploads; preserve the user's preference rather than enabling telemetry during setup.

For static installation checks, use `gflow --help`, package metadata and local `gflow models list` only. By default `gflow doctor` contacts `flow.google.com` to probe the default profile's credits unless `GFLOW_CLI_WIRE_READS=0` is set, and authentication/status/balance checks may open Chrome or contact Google. A setup-only or no-testing request does not authorize account probes, sample generation or a full workflow test; reserve live `gflow doctor` and auth/balance checks for explicitly authorized readiness checks. Report installed, configured, authenticated and end-to-end verified as distinct states.

## Choose the allowance and budget

Flow image quotas, Flow video credits, Antigravity usage and Colab compute units are separate. Use Google's current account UI and [Flow credit documentation](https://support.google.com/flow/answer/16526234?hl=en) and [image limits](https://support.google.com/flow/answer/16729550?hl=en); do not encode a permanent tier allowance or price in prompts.

- Select the model explicitly. `nano2` and `nano-pro` are Nano Banana options. `veo-lite` is a Veo option; `veo-lite-lp` is Lower Priority and requires verified account eligibility and a zero-credit quote. Check availability rather than substituting a different model silently.
- `gflow models list` describes the installed catalog, not proof that an account exposes every model. Avoid new dependencies on models approaching retirement; consult current official notices and the account's controls.
- `gflow credits user --json` reports a balance, not a reliable daily/monthly breakdown. In this release, subscription/tier fields are null and the balance mapping has not been validated on a paid plan. Compare with the account before relying on it. Do not promise selectable daily-first spending or infer remaining daily allowance from the total.
- Use image quota and eligible zero-credit video when appropriate. For billed requests, carry the user's whole-job budget forward. `gflow_generate_video`, `gflow_extend_video` and `gflow_edit_video` accept per-call `max_credits`; set it no higher than the remaining budget. Count all outputs, retries, edits and upscales against the budget as applicable. `GFLOW_CLI_MAX_CREDITS` is only a per-command default, not a whole-conversation cap.
- The pinned MCP `gflow_upscale_video` and CLI `video upscale` expose no per-call credit cap. On the supported `flow.google.com` route, 4K upscaling uses `GFLOW_CLI_MAX_CREDITS` from the executing process instead. Under a credit budget, do not request billed upscaling unless that active process setting is verified to be at or below the remaining budget and the route enforces its quote. An edited config file does not change an already-running server. If the condition cannot be met, omit the upscale or report it blocked; do not send a nonexistent `max_credits` parameter.
- A skill's ledger is guidance, not hard enforcement. When the user requires a strict aggregate cap, use a budget-enforcing orchestrator if available. Otherwise disclose the limitation and do not submit until enforcement exists or the user explicitly accepts best-effort tracking or changes the cap requirement. An uncertain previous charge reserves its worst-case amount until reconciled. Other devices/family usage can invalidate local balance estimates.
- A missing or over-limit quote must stop a capped request. Do not bypass the cap with `--no-max-credits`, use purchased overage, buy top-ups, switch accounts or fall back to separately billed APIs without authorization covering that change. Zero-cost operations still require authorization to generate.

## Produce, recover and deliver

1. Turn the brief into a shot list, explicit model choices, reference assets, aspect ratio, desired duration and output directory. Let the current agent write prompts; gflow's optional prompt tools, TTS and transcription can call separately configured external services and are not automatically covered by the Flow subscription.
2. Reuse a project/profile and submit sequentially unless the installed implementation explicitly supports the requested concurrency. Keep prompts and media IDs with each shot. For image-to-video, use the generated image's verified local file as the start/reference asset; do not assume an arbitrary UUID works across projects or UI variants.
3. Prefer the discovered `gflow_generate_image` and `gflow_generate_video` MCP tools. Inspect the schema for `model`, `out_file`, `wait`, references and video `max_credits`; MCP names and CLI flags are not interchangeable. For a CLI path, inspect `gflow image t2i --help` and `gflow video t2v --help`. `--out-file` selects a file; `-o/--output` selects a response format.
4. Resolve the returned job to completion using the installed interface. Preserve partial results and distinguish submitted, completed and downloaded states. A timeout or cancellation does not prove Google stopped or refunded the generation. On errors, inspect `charged` (`yes`, `no`, `maybe`) and `next_action`; do not automatically resubmit a possibly charged job.
5. Recover an existing asset from its project/catalog when possible rather than regenerate it. Check installed `gflow_download_media` support for that media type; do not assume the video recovery path handles images. A write failure can leave useful media in Flow even when no local file exists.
6. Preserve original images/clips, prompts, references, model IDs, project/media IDs, actual local paths, quote/reservation records and any observed credit changes. Verify files and measured durations before editing; keep a short per-run manifest outside the public skill repository. Do not label an estimate as Google-confirmed billing.

For an authorized finished-video request, continue through local editing and the main skill's export/visual checks. For raw assets, verify each non-empty local file (dimensions/duration/decode and a visual check) before returning its actual path. For setup-only, report remaining login and testing steps without producing samples. Generated product scenes are concepts or illustrations, never proof of a real UI interaction.

Further interface details: [MCP tools](https://github.com/ffroliva/gflow-cli/blob/v0.107.0/docs/MCP.md), [configuration](https://github.com/ffroliva/gflow-cli/blob/v0.107.0/docs/CONFIGURATION.md), [account limitations](https://github.com/ffroliva/gflow-cli/blob/v0.107.0/docs/ACCOUNT_SAFETY.md), [Antigravity MCP](https://antigravity.google/docs/cli/mcp/).
