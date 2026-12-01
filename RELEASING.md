# Releasing PixelBrain32

Hardware and firmware are versioned independently in this repository. A Git tag identifies a repository commit;
the prefix identifies the component being released. Do not move or reuse a published tag, or replace its
manufacturing files with a different design.

| Component | Example tag | Release |
| --- | --- | --- |
| Hardware | `hw-v1.0.0` | First manufactured board; silkscreen says `HW 1.0.0` |
| Firmware beta | `fw-v0.1.0-beta.1` | GitHub pre-release |
| Firmware stable | `fw-v1.0.0` | GitHub release |

These are conventions and examples, not claims that a board or firmware has passed testing. Hardware version numbers
do not certify electrical safety. Record which hardware revisions firmware has actually been tested on; identify
expected but untested compatibility separately. The `min_version` in the ESPHome YAML is the minimum ESPHome version,
not the PixelBrain32 firmware version.

## Before either release

1. Select the intended committed revision and check `git status` for uncommitted changes. Confirm the revision,
   version and scope with the person requesting the release.
2. Check local and remote tags and releases for the intended name. Do not overwrite an existing tag or release.
3. Run the relevant checks below and resolve failures. Never include secrets in release notes or artifacts.

## Hardware

1. Confirm the design and intended parts against the [power and safety guidance](README.md#power-and-safety):
   fuse characteristics, connector and wire ratings, strip fault paths, supply protection and expected load.
   Record unresolved limitations. Voltage, current-sharing and thermal measurements require actual hardware;
   do not represent a desk review or passing KiCad checks as physical validation.
2. Run KiCad ERC, PCB DRC and schematic parity on the release commit. Preview the intended label on both silkscreen
   layers, and check its clearance and readability. For example, use `-D "PB_VERSION=HW 1.0.0"` with KiCad's PCB
   DRC and Gerber export commands; the default `dev` or a commit hash is not the final label.
3. After the requester approves publication, create and push the `hw-vX.Y.Z` tag on the selected commit. The
   [fabrication workflow](.github/workflows/fabrication.yml) validates the tag, runs the checks and publishes a
   release containing the Gerber ZIP. Manual workflow runs instead use a short commit hash and do not publish.
4. Verify the workflow succeeded, the release points to the intended commit, and the ZIP contains the expected
   layers and separate plated and non-plated drills. Check the actual ZIP in the manufacturer's upload preview,
   including both silkscreens, holes, dimensions and manufacturing settings, before ordering. Retain the ZIP used
   for the order. Update release notes with design limitations and the tested or untested status.

If publication fails or a release already exists, inspect the tag, workflow and release before deciding how to
recover. Do not move the tag or overwrite an existing artifact. A changed board design needs a new hardware version.

## Firmware

1. Review [pixelbrain32.yaml](pixelbrain32.yaml), run the relevant YAML and firmware validation, and record the
   ESPHome version and results. Use `esphome config` with a local secrets file, and compile where possible without
   exposing secrets in logs. Distinguish configuration validation or compilation from hardware testing.
2. Record tested hardware revisions and any expected but untested compatibility. Include relevant OTA encryption,
   upgrade and migration instructions in the release notes.
3. After the requester approves publication, create and push the `fw-vX.Y.Z` tag, or a pre-release tag such as
   `fw-vX.Y.Z-beta.1`, on the selected commit. Create the GitHub release manually and mark beta versions as
   pre-releases. Firmware tags do not trigger the fabrication workflow.
4. Verify the release tag, notes and pre-release status. Firmware releases identify the configuration source; do
   not upload a device-specific binary containing credentials or secrets.
