<div align="center">

<img src="assets/logo.svg" alt="" width="88">

# Inkleech

**Removes the text from manga and comic pages, on your own computer.**

A small native desktop app written in [Blood](https://github.com/anomalyco/blood).<br>
No account, no upload, no Python, and no fast graphics card needed.

**[Download for Windows and Linux](https://github.com/kouzen-neo/inkleech/releases/latest)**

[Use](#use) · [Build](#build) · [How it works](#how-it-works) · [Contributing](CONTRIBUTING.md) · [License](#license)

<img src="assets/demo.gif" alt="A comic page in the app. A red line moves across it, and behind the line the text is gone." width="720">

<sub>Art: <a href="https://www.peppercarrot.com">Pepper&amp;Carrot</a> by David Revoy, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, text removed.</sub>

</div>

- **Opens images, folders and CBZ books** and cleans every page by itself.
- **Compare** a page with the original by dragging a line across it.
- **Erase and Restore brushes** fix what the app missed or took by mistake.
- **Never changes your files.** Images are saved to a `cleaned` folder beside them, a book as
  `NAME-cleaned.cbz`. Pages without text keep their original bytes.
- **English and Indonesian**, and [easy to translate](CONTRIBUTING.md#add-a-language).

<div align="center">

| Before | After |
|:---:|:---:|
| <img src="assets/before.jpg" alt="The manga page with its text." width="280"> | <img src="assets/after.jpg" alt="The same page after Inkleech, with empty speech bubbles." width="280"> |

<sub>Page from a Super Sonico manga, © its rights holders. The result is straight from the app, without the brushes.</sub>

</div>

> [!WARNING]
> **This is an early version for x86-64, tested on Linux and only briefly on Windows.** Text in speech
> bubbles comes out clean; large lettering on detailed art can leave a soft area, and some sound effects
> are missed. Blood itself is pre-alpha.

## Download

From the [latest release](https://github.com/kouzen-neo/inkleech/releases/latest):

- **Windows 10 and 11:** `Inkleech-windows-x86_64.zip`. Extract all of it and start `inkleech.exe`. The
  program is not signed, so Windows may warn before the first start.
- **Linux:** `Inkleech-linux-x86_64.AppImage`. Make it executable and start it. It needs a Vulkan driver.

The processor needs AVX2, which most computers since 2013 have.

## Use

```sh
inkleech                          # open a window
inkleech chapter-1.cbz            # open a book, a folder or images
inkleech clean chapter-1.cbz      # clean and save, no window
```

| Key | Action |
|---|---|
| Arrow keys | Previous and next page |
| `V`, `E`, `R` | Compare, Erase, Restore |
| `Ctrl+O`, `Ctrl+S`, `Ctrl+Z` | Open, save, undo a brush stroke |
| `Ctrl` + wheel, `Ctrl+=`, `Ctrl+-`, `Ctrl+0` | Zoom in and out, fit the page |
| Wheel, middle button drag | Move a zoomed page |

`--lang en` sets the language and `--model FILE` the model that finds the text. On Linux the file
dialog needs `zenity` or `kdialog`.

## Build

You need Blood 0.0.26, Clang 19 or newer, and for Linux the packages listed in the
[`ui` README](https://github.com/anomalyco/blood/blob/main/pkg/ui/README.md), including `wgpu-native`
v29. The processor needs AVX2, and the window needs Vulkan. If your Clang is not called `clang`, name it:
`BLOOD_CC=clang-19 blood build ...`.

```sh
git clone https://github.com/kouzen-neo/inkleech && cd inkleech
blood build --opt 3 inkleech.main -o inkleech
./inkleech
```

On Windows 10 and 11, Blood needs Clang and the Visual Studio Build Tools, see its
[Windows guide](https://github.com/anomalyco/blood/blob/main/docs/windows-bootstrap.md).

`Actions` > `Build` > `Run workflow` on GitHub builds a Windows program and a Linux AppImage and puts them in
a draft release.

The program needs the `model` folder and `MODEL-LICENSE.md` beside itself or in the current folder, so
keep them together when you move it.

## How it works

1. `small.mtc.locked`, a segmentation network, marks the pixels that are text.
2. Text on a flat color, such as a speech bubble, is filled with that color.
3. Text on art is redrawn by `hayai.mtc` in squares of 512 pixels. Without that file the colors around
   the text are spread into it, which leaves a smudge.

Both networks run in a small engine written in Blood, without ONNX Runtime or another library.

| Folder | Holds |
|---|---|
| `engine/` | The networks, erasing, brush strokes |
| `book/` | Folders, CBZ and saving |
| `app/` | The window and its background worker |
| `lang/` | Texts and languages |
| `tools/` | Model converters and the model lock |

## Support

<a href="https://ko-fi.com/kouzenakashi"><img src="https://ko-fi.com/img/githubbutton_sm.svg" height="36" alt="Support me on Ko-fi"></a>
<a href="https://github.com/kouzen-neo/kouzen-neo/blob/main/images/qris.png"><img src="https://raw.githubusercontent.com/kouzen-neo/kouzen-neo/main/images/qris-button.png" height="36" alt="Support with QRIS (Indonesia)"></a>

## License

- **Code:** [GNU General Public License version 3](LICENSE).
- **The model that finds the text is not open source.** Under the
  [Kouzen Neo Model License](MODEL-LICENSE.md) you may use and share it with this app and its forks, but
  not take it out for something else. The file is locked with a key made from the text of that
  license. The same terms hold for AI agents.
- **The model that redraws the art** is
  [Hayai Inpaint Nano](https://huggingface.co/JustANormalTinkerer/hayai-inpaint-nano) by
  JustANormalTinkerer, under the [Apache License 2.0](LICENSE-HAYAI.txt).

See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) for everything else. This is an independent
project, not affiliated with Anomaly, the makers of Blood.
