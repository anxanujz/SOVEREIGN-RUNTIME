#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Build on a disposable native ARM64 Linux CI host. Never run on Android.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
source runtime/lock.env
[[ $(uname -m) == aarch64 ]] || { echo "Native ARM64 Linux runner required" >&2; exit 2; }
[[ $EUID == 0 ]] || { echo "Host root is required on a disposable Linux runner; no device root is used" >&2; exit 2; }
[[ $SNAPSHOT =~ ^[0-9]{8}T[0-9]{6}Z$ && $SUITE == bookworm ]]
export SOURCE_DATE_EPOCH
SOURCE_DATE_EPOCH=$(date -u -d "${SNAPSHOT:0:4}-${SNAPSHOT:4:2}-${SNAPSHOT:6:2} ${SNAPSHOT:9:2}:${SNAPSHOT:11:2}:${SNAPSHOT:13:2}" +%s)
version=${1:?Provide a version, for example v0.1.0-dev.1}
out=${2:-dist}
[[ ! -e $out ]] || { echo "Output directory already exists" >&2; exit 2; }
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
keyring=/usr/share/keyrings/debian-archive-keyring.gpg
[[ -r $keyring ]]
base="https://snapshot.debian.org/archive/debian/$SNAPSHOT/"
security="https://snapshot.debian.org/archive/debian-security/$SNAPSHOT/"
cat > "$work/sources.list" <<APT
deb [check-valid-until=no signed-by=$keyring] $base $SUITE main
deb [check-valid-until=no signed-by=$keyring] $security $SUITE-security main
deb-src [check-valid-until=no signed-by=$keyring] $base $SUITE main
deb-src [check-valid-until=no signed-by=$keyring] $security $SUITE-security main
APT
for profile in minimal full; do
  if [[ $profile == minimal ]]; then list=$MINIMAL; else list=$FULL; fi
  root="$work/$profile"
  mmdebstrap --mode=root --variant=minbase --architectures=arm64 --format=directory \
    --aptopt='Acquire::Retries "3"' --include="$list" --keyring="$keyring" \
    "$SUITE" "$root" "$work/sources.list"
  # Copy exact guest APT source configuration; its trust anchor is packaged inside the guest.
  install -m 0644 "$work/sources.list" "$root/etc/apt/sources.list"
  chroot "$root" /bin/bash --noprofile --norc -ec '
    test "$(dpkg --print-architecture)" = arm64
    for cmd in bash apt coreutils busybox; do
      case $cmd in
        coreutils) /usr/bin/ls --version >/dev/null ;;
        *) "$cmd" --help >/dev/null ;;
      esac
    done
  '
  if [[ $profile == full ]]; then
    chroot "$root" /bin/bash --noprofile --norc -ec '
      python3 -c "import ssl; print(ssl.OPENSSL_VERSION)"
      python3 -m pip --version
      node -p process.arch | grep -qx arm64
      npm --version; git --version; curl --version; wget --version; openssl version
      clang --version; make --version; cmake --version; zip -v; unzip -v
      cd /tmp
      printf "int main(void){return 0;}\\n" > smoke.c
      clang smoke.c -o smoke
      ./smoke
      rm smoke smoke.c
    '
  fi
  LC_ALL=C chroot "$root" dpkg-query -W -f='${db:Status-Abbrev}\t${Package}\t${Version}\t${Architecture}\t${source:Package}\t${source:Version}\n' > "$work/$profile.tsv"
  # Transient machine identity, package-manager output and pseudo-filesystems do not belong to images.
  rm -f "$root/etc/machine-id" "$root/var/lib/dbus/machine-id" "$root/etc/resolv.conf"
  : > "$root/etc/machine-id"
  for path in tmp var/tmp var/log var/lib/apt/lists var/cache/apt/archives dev proc sys run; do
    if [[ -d "$root/$path" && ! -L "$root/$path" ]]; then
      find "$root/$path" -mindepth 1 -xdev -delete
    fi
  done
  tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --format=gnu --numeric-owner --one-file-system \
    -C "$root" -cf - . | gzip -n -6 > "$work/$profile-rootfs.tar.gz"
done
python3 scripts/package_guest.py build "$version" "$SNAPSHOT" "$work" "$out"
python3 scripts/package_guest.py verify "$out"
