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

`--lang en` sets the language and `--model FILE` the model that finds the text. The program reads two
models from the `model` folder beside itself or in the current folder:

- `small.mtc` finds the text.
- `hayai.mtc` redraws the art behind it. Without this file the app still works, but text on art
  leaves a smudge.

Make the second one yourself (needs Python with `numpy`, `onnx` and `onnxruntime`): download
`hayai_inpaint_nano_512.onnx` from
[Hayai Inpaint Nano](https://huggingface.co/JustANormalTinkerer/hayai-inpaint-nano) and run
`python tools/convert_fill.py hayai_inpaint_nano_512.onnx model/hayai.mtc`.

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

The model that finds the text is a separate download under its own
[model license](MODEL-LICENSE.md). It is free to use with this app, but it is not open source and may
not be shared again.

The model that redraws the art is Hayai Inpaint Nano by JustANormalTinkerer, under the
[Apache License 2.0](LICENSE-HAYAI.txt). `hayai.mtc` holds its weights in this app's own format.
