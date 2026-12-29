#!/bin/sh
# Packs ./inkleech, the models and the libraries most desktops lack into one AppImage.
# Usage, from the repository root: tools/appimage.sh OUTPUT
# Needs curl and patchelf. The libraries that must match the computer (graphics, fonts, C library) stay out.
set -eu
out=$1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
dir=$work/Inkleech.AppDir
app=$dir/usr/lib/inkleech
mkdir -p "$app/model" "$dir/usr/share/doc"

cp inkleech LICENSE LICENSE-HAYAI.txt MODEL-LICENSE.md THIRD-PARTY-NOTICES.md "$app/"
cp model/small.mtc.locked model/hayai.mtc "$app/model/"
for name in libwgpu_native.so libxkbcommon.so.0 libxcb-randr.so.0; do
    path=$(ldd inkleech | awk -v n="$name" '$1 == n { print $3 }')
    [ -f "$path" ] || { echo "$name not found" >&2; exit 1; }
    cp -L "$path" "$app/$name"
done
for package in libxkbcommon0 libxcb-randr0; do
    cp "/usr/share/doc/$package/copyright" "$dir/usr/share/doc/$package.txt"
done
patchelf --set-rpath '$ORIGIN' "$app/inkleech"

cp assets/inkleech.png "$dir/inkleech.png"
cat > "$dir/inkleech.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Inkleech
Comment=Removes the text from manga and comic pages
Comment[id]=Menghapus teks dari halaman manga dan komik
Exec=inkleech %F
Icon=inkleech
Categories=Graphics;
MimeType=application/vnd.comicbook+zip;image/png;image/jpeg;image/webp;
Terminal=false
EOF
cat > "$dir/AppRun" <<'EOF'
#!/bin/sh
exec "${APPDIR:-$(dirname "$(readlink -f "$0")")}/usr/lib/inkleech/inkleech" "$@"
EOF
chmod +x "$dir/AppRun"

fetch() {
    curl -fsSL --retry 5 -o "$work/$1" "$2"
    echo "$3  $work/$1" | sha256sum -c --quiet
}
fetch appimagetool https://github.com/AppImage/appimagetool/releases/download/1.9.0/appimagetool-x86_64.AppImage \
    46fdd785094c7f6e545b61afcfb0f3d98d8eab243f644b4b17698c01d06083d1
fetch runtime https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-x86_64 \
    2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d
chmod +x "$work/appimagetool"
ARCH=x86_64 "$work/appimagetool" --appimage-extract-and-run --no-appstream --runtime-file "$work/runtime" "$dir" "$out"
