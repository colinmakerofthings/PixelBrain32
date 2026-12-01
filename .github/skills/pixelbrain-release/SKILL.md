---
name: pixelbrain-release
description: Prepare or publish independent PixelBrain32 hardware and firmware releases.
---

# PixelBrain32 releases

Follow [RELEASING.md](../../../RELEASING.md) as the release checklist. Determine whether the request is for
hardware or firmware, the intended version and commit, and whether publication is requested. Ask when any of these
is unclear. Preparing a release does not authorize pushing a tag or publishing a GitHub release; obtain explicit
confirmation before doing so.

Check the worktree and local and remote tags first. Never commit unrelated changes, move or reuse a published tag,
overwrite an existing release artifact, or publish secrets. Stop and report failed or unavailable checks.

For hardware, use `hw-vX.Y.Z`. Review the safety and fabrication prerequisites, run KiCad ERC, DRC and parity,
and verify the actual `HW X.Y.Z` label on both silkscreens before publication. After publication, inspect the
workflow, release ZIP and manufacturer preview. Do not claim electrical or thermal validation without measurements.
Manual fabrication workflow runs produce a commit-hash label and do not publish a release. Do not publish a
hardware release for a firmware-only change.

For firmware, use `fw-vX.Y.Z` or a pre-release tag such as `fw-vX.Y.Z-beta.1`. Validate the ESPHome configuration
as far as the environment permits, publish betas as GitHub pre-releases, and document OTA migration and hardware
compatibility. Distinguish tested hardware from expected but untested compatibility; do not claim a hardware test
was performed when it was not.

Report the exact revision and tag, checks performed, release and artifacts if published, and outstanding checks.
