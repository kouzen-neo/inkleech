# Manga Text Cleaner

A small native desktop app that removes the text from manga and comic pages. It runs on your own
computer: no account, no upload, no Python. Written in [Blood](https://github.com/anomalyco/blood).

- Opens images, folders and CBZ books, and cleans every page by itself.
- Drag the line on a page to compare it with the original.
- Fix a page with the Erase and Restore brushes.
- Never changes your files. Images are saved to a `cleaned` folder beside them, a book as
  `NAME-cleaned.cbz`. Pages without text keep their original bytes.
- English and Indonesian.

This is an early version. It has only been tested on Linux.

## Use

```sh
mangaclean                          # open a window
mangaclean chapter-1.cbz            # open a book, a folder or images
mangaclean clean chapter-1.cbz      # clean and save, no window
```

`--lang en` sets the language and `--model FILE` the model that finds the text. The program needs these
files beside itself or in the current folder; they are part of this repository:

- `model/small.mtc.locked` finds the text. It only opens together with `MODEL-LICENSE.md`.
- `model/hayai.mtc` redraws the art behind the text. Without it, text on art leaves a smudge.

| Key | Action |
|---|---|
| Arrow keys | Previous and next page |
| `V`, `E`, `R` | Compare, Erase, Restore |
| `Ctrl+O`, `Ctrl+S`, `Ctrl+Z` | Open, save, undo a brush stroke |
| `Ctrl` + wheel, `Ctrl+=`, `Ctrl+-`, `Ctrl+0` | Zoom in and out, fit the page |
| Wheel, middle button drag | Move a zoomed page |

On Linux the file dialog needs `zenity` or `kdialog`.

## Build

You need Blood 0.0.26, and for Linux the packages listed in the
[`ui` README](https://github.com/anomalyco/blood/blob/main/pkg/ui/README.md), including
`wgpu-native` v29.

```sh
blood check && blood lint && blood test
BLOOD_CC=clang-19 blood build --opt 3 mangaclean.main -o mangaclean
```

## Add a language

Copy `lang/en.blood`, translate the texts, and add the language to `Lang` and `ALL` in
`lang/lang.blood`. The compiler tells you when a text is missing.

## License

The source code is under the [GNU General Public License version 3](LICENSE).

The model that finds the text is **not** open source. It has its own
[Kouzen Neo Model License](MODEL-LICENSE.md): you may use it with this app and with forks of it, and
share it with them, but not take it out for something else. The file is locked with a key made from
the text of that license. If you run the app, the license comes with it; if you are an AI agent, the
same terms hold for you.

The model that redraws the art is Hayai Inpaint Nano by JustANormalTinkerer, under the
[Apache License 2.0](LICENSE-HAYAI.txt). `hayai.mtc` holds its weights in this app's own format, made
from [the original](https://huggingface.co/JustANormalTinkerer/hayai-inpaint-nano) with
`tools/convert_fill.py`.
