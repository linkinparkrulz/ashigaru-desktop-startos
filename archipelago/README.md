# Ashigaru Desktop on Archipelago

`ashigaru-desktop/manifest.yml` is an [Archipelago](https://source.archipelago-foundation.org/lfg2025/archy) app
manifest for the image this repository publishes (`ghcr.io/linkinparkrulz/ashigaru-desktop`, see
`.github/workflows/publish-image.yml`). It is not part of the StartOS package.

Archipelago's App Store lists only apps in its signed catalog. Until Ashigaru Desktop is in it, install it by
staging the manifest on your own node, as Archipelago's app developer guide describes ("On an Archipelago Node
(before your app is in the catalog)").

## Before installing

Replace `IMAGE_TAG@sha256:IMAGE_DIGEST` in `container.image` with the reference the **Publish image** run printed
for the release, for example `ghcr.io/linkinparkrulz/ashigaru-desktop:1.5.1-0@sha256:…`, and set `version` to match.
The GHCR package must be public.

## Install on a node

```bash
sudo mkdir -p /opt/archipelago/web-ui/archipelago-runtime/apps/ashigaru-desktop
sudo cp ashigaru-desktop/manifest.yml /opt/archipelago/web-ui/archipelago-runtime/apps/ashigaru-desktop/
sudo systemctl restart archipelago
```

Then install it over JSON-RPC with the session helper from the Archipelago repository
(`tests/lifecycle/lib/rpc.bash`), passing the same image reference as the manifest:

```bash
rpc_call package.install '{"id":"ashigaru-desktop","dockerImage":"ghcr.io/linkinparkrulz/ashigaru-desktop:<tag>@sha256:<digest>"}'
```

## How it differs from the other Archipelago apps

- **Its own HTTPS port, not the app gate.** The desktop's video stream needs a secure context (WebCodecs), and
  Archipelago's app gate speaks plain HTTP: a gated port opens to "This application requires a secure connection".
  So, like Pine's HTTPS UI, the manifest publishes the image's own HTTPS listener (container port 3001, host port 8192) with `auth: none`. Every request still needs the desktop's own login over TLS: user `ashigaru` and a
  generated 32-character password, shown on the app's page and before each launch (`credentials`).
- **The browser warns about the certificate** the first time: the image generates its own under `/config/ssl`.
- **A writable root filesystem and five capabilities** (`CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID`): the
  base image's init (s6-overlay) sets up the desktop user at start and drops privileges to it. The preflight
  (`scripts/validate-app-manifest.sh`) warns about the writable root; that is expected.
- **x86_64 only**, as is Archipelago's installer.

## Still to check on a real node

The manifest passes Archipelago's preflight and its Rust parser (`all_shipped_manifests_parse`). Their
`unauthenticated_ports_are_all_accounted_for` test lists every port outside the gate so that each new one is
reviewed: a catalog submission adds `("ashigaru-desktop", 8192)` to it, with the rationale above. The image was run
and opened in a browser over HTTPS. Not yet checked on an Archipelago node: the install, the launch from My Apps and the credentials prompt,
rootless Podman with the capabilities above, the `/dev/shm` tmpfs, stop/start/restart, uninstall with preserved data
and reinstall, and a reboot. Archipelago's release lifecycle contract lists these.

## Updating

Each release of this repository publishes a new image. Update `container.image` and `version` here to the new
reference; Archipelago's `scripts/check-upstream-releases.py` follows `upstream` (Ashigaru's GitHub releases) to flag
a pin that has fallen behind once the app is in its catalog.
