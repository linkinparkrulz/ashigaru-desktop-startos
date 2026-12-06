# Updating the upstream version

This package wraps the Ashigaru Desktop Linux release from `linkinparkrulz/ashigaru-desktop`. It installs the upstream `Ashigaru-<version>-x86_64.AppImage` (Linux releases ship only as an AppImage from 1.5.0) into a LinuxServer Selkies webtop image. The AppImage is checked against the release's `SHA256SUMS`, which is pinned by its own hash, then unpacked with `--appimage-extract`.

## Automatic bump (linkinparkrulz/ashigaru-desktop-startos)

The package is published from its fork, [Start9-Community/ashigaru-desktop-startos](https://github.com/Start9-Community/ashigaru-desktop-startos): a change merged into its `main` is tagged and released to the Start9 Community registry. This repository keeps a copy of that `main`, minus its publishing workflows, plus the **Upstream watch**:

1. Daily, the watch checks for a new published Ashigaru Desktop release. It verifies the release's BIP47 signature and hash chain (`.github/scripts/upstream_bump.py`) and applies the bump below to a checkout of Start9-Community's `main`.
2. It pushes that as `upstream/v<version>` here and opens an issue here with a link that opens the pull request into Start9-Community, title and description filled in. **Build** can be run on the branch here for a `.s9pk` to sideload.
3. Rewrite the release notes in the pull request and merge it there. That publishes the package. The image for Umbrel and Archipelago is built from Start9-Community's release tag by [ashigaru-desktop-store](https://github.com/linkinparkrulz/ashigaru-desktop-store).

**Arm (aarch64).** The package builds for x86_64 until a release also ships `Ashigaru-<version>-aarch64.AppImage`. The watch's bump for that release turns the Arm build on as well: the `Dockerfile` fetches the AppImage of the architecture it is built for (`ARG TARGETARCH`), and `startos/manifest/index.ts` lists `aarch64` beside `x86_64`. The pull request says so; check the Build makes a package for each. From then on a release without an aarch64 AppImage is refused.

Merge Start9-Community's `main` into `main` here after each change there. The watch pushes with the default `GITHUB_TOKEN`, which may not push commits that change workflow files, so it fails if Start9-Community's workflows changed since the last merge.

## Determining the upstream version

- **Ashigaru Desktop** (`linkinparkrulz/ashigaru-desktop`, https://github.com/linkinparkrulz/ashigaru-desktop):

  ```
  gh release view -R linkinparkrulz/ashigaru-desktop --json tagName -q .tagName
  ```

  Pinned as `ASHIGARU_VERSION` in `Dockerfile` (the tag is `v<version>`; the pin omits the `v`).

## Applying the bump

- **Ashigaru Desktop**:
  1. Download the new release's `SHA256SUMS`, `MESSAGE.txt` and `RELEASE-BIP47-SIGNATURE.txt`.
  2. Confirm `RELEASE-BIP47-SIGNATURE.txt` names `Address: 1K8CDoBYWBuaeAhejLAk5hiACAgbbPnDCJ`, the `ASHIGARU_SIGNER` pinned in `Dockerfile`. If it names any other address, stop: the signing key has changed, and a new one must be confirmed out of band before it is pinned.
  3. Run `sha256sum SHA256SUMS` and confirm it matches the `SHA256(SHA256SUMS):` line in `MESSAGE.txt`.
  4. Set `ARG ASHIGARU_VERSION` and `ARG ASHIGARU_SUMS_SHA256` in `Dockerfile` to the new version and that hash.

  The build verifies the signature against `ASHIGARU_SIGNER`, requires `MESSAGE.txt` to name the pinned tag, re-checks the hash against `MESSAGE.txt`, and checks the AppImage against `SHA256SUMS`, so a skipped step fails the build rather than shipping an unverified binary. The build downloads from the public release URL, so it fails while the upstream release is still a draft.

- **Selkies base image**: `Dockerfile` pins `ghcr.io/linuxserver/baseimage-selkies:debiantrixie` by release tag and digest, the same pin Start9's Bisq package uses. Verify the current tag with:

  ```
  docker buildx imagetools inspect ghcr.io/linuxserver/baseimage-selkies:debiantrixie
  ```

  When updating the base, pick the newest stable Debian Trixie release (skip `dev` tags) and replace both the tag and digest in the `FROM` line. Keep the flattened image's `ENV` block in sync with the base image's runtime environment, keeping `START_DOCKER=false`.
