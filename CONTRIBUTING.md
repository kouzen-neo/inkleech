# Contributing

Bug reports, translations and pull requests are welcome.

## Report a page that comes out wrong

Open an issue with the page, or the part of it that shows the problem, and say what is wrong: text left
behind, art erased, or a bad patch. Only share pages you are allowed to share.

## Change the code

```sh
blood check && blood lint && blood test
```

All three must pass. The build is described in the [README](README.md#build). Keep a change to one
subject and add a test for a fixed bug.

Contributed code falls under the [GPL version 3](LICENSE), like the rest of the code.

## Add a language

1. Copy `lang/en.blood`, name the file and its function after the language code, and translate the
   texts. Keep every `{}`.
2. Add the language to `Lang`, `ALL`, `Lang.strings` and `Lang.from_code` in `lang/lang.blood`.
3. Run `blood check`. The compiler tells you when a text is missing.

## The text model

`model/small.mtc.locked` is not open source; see [MODEL-LICENSE.md](MODEL-LICENSE.md). Pull requests
can't change that license or the model. Editing the license, even its line breaks, stops the model from
opening.
