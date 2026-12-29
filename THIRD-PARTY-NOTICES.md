# Third-Party Notices

The code of Inkleech is under the GNU General Public License version 3 (see
[LICENSE](LICENSE)). It uses the following works of others.

## Hayai Inpaint Nano: Apache License 2.0

`model/hayai.mtc` holds the weights of this model, converted to this app's own format with
`tools/convert_fill.py`. The steps around the network in `engine/fill.blood` follow the model.

- By JustANormalTinkerer
- License text: [LICENSE-HAYAI.txt](LICENSE-HAYAI.txt)
- Source: <https://huggingface.co/JustANormalTinkerer/hayai-inpaint-nano>

## Blood: MIT License

The program is built with Blood, its standard library and its packages `image`, `ui`, `ui.app`,
`motion` and `zip`. Blood lists the works it contains in its own
[notices](https://github.com/anomalyco/blood/blob/main/THIRD-PARTY-NOTICES.md).

- Copyright (c) 2026 Anomaly
- Source: <https://github.com/anomalyco/blood>

## wgpu-native: MIT License or Apache License 2.0

The Linux window is drawn with this library. It is not in this repository, but the AppImage holds it. The
text of the Apache License 2.0 is in [LICENSE-HAYAI.txt](LICENSE-HAYAI.txt).

- By the gfx-rs developers
- Source: <https://github.com/gfx-rs/wgpu-native>

## libxkbcommon and libxcb-randr: MIT and X11 licenses

Only the AppImage holds these two libraries, taken from Debian. Their license texts are inside it, in
`usr/share/doc`.

- Sources: <https://xkbcommon.org> and <https://xcb.freedesktop.org>

## Pepper&Carrot: Creative Commons Attribution 4.0

`assets/demo.gif` and `assets/social-preview.png` show panels from episode 21 of this comic, cropped and
with the text removed.

- By David Revoy
- License: <https://creativecommons.org/licenses/by/4.0/>
- Source: <https://www.peppercarrot.com>

## Manga page in the README

`assets/before.jpg` and `assets/after.jpg` show a page from a Super Sonico manga, in the second one with its
text removed. The page belongs to its rights holders and is not covered by the licenses of this repository.
