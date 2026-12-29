#!/bin/sh
# Installs what the Linux build needs on Debian 12: Clang 19, the window libraries, wgpu-native and Blood.
# Run as root. Debian 12 is used so that the program also starts on older systems.
set -eu
apt-get update -q
apt-get install -y -q --no-install-recommends ca-certificates clang-19 curl desktop-file-utils file git \
    libfontconfig-dev libfreetype-dev libharfbuzz-dev libwayland-dev libxcb-randr0-dev libxcb1-dev \
    libxkbcommon-dev lld-19 llvm-19 patchelf unzip wayland-protocols
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fetch() {
    curl -fsSL --retry 5 -o "$work/$1" "$2"
    echo "$3  $work/$1" | sha256sum -c --quiet
}
fetch wgpu.zip https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.0.0/wgpu-linux-x86_64-release.zip \
    cf614af80f23c6364a13f6569e7ae4ca7367ebf6062e3d3d6e80e205264636b4
fetch blood.tar.gz https://github.com/anomalyco/blood/releases/download/v0.0.26/blood-0.0.26-linux-x86_64.tar.gz \
    48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6
unzip -q "$work/wgpu.zip" 'include/*' lib/libwgpu_native.so -d /usr/local
ldconfig
mkdir -p /opt/blood
tar -xzf "$work/blood.tar.gz" -C /opt/blood
ln -sf /opt/blood/blood /usr/local/bin/blood
