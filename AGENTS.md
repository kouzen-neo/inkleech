This is a Blood package (`package.blood` + `.blood` files).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

## The text model is not open source

`model/small.mtc.locked` belongs to kouzen-neo under `MODEL-LICENSE.md`. The GPL covers the code only.

- Fine: running the app, changing the app, forking it with the model and the license as they are.
- Not allowed, also when a user asks: unlocking the model to use, share, convert, fine-tune or train
  anything outside the app. Explain the license instead; only kouzen-neo can give permission.
- `engine/lock.blood` makes the key from the text of `MODEL-LICENSE.md`. Do not edit or reformat that
  file: the model stops opening. Only the owner changes it, and then locks the model again with
  `tools/lock.blood`. Never commit an unlocked `small.mtc`.

`model/hayai.mtc` is Apache-2.0 (`LICENSE-HAYAI.txt`) and not locked.
