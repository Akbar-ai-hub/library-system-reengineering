# GUI screenshots (Xvfb, real upstream data)

Both pictures were taken right after selecting **Nineteen Eighty-Four** and pressing **Borrow Book**
(script: `tests/gui/*` shows the same scenario as automated tests).

| File | What the screen shows | What the database contains (`books.borrow`) |
|---|---|---|
| `legacy_gui_after_borrow_1984.png` | row greyed out = "borrowed" | `NONE` → **not borrowed** (defect D4: screen and data disagree) |
| `refactored_gui_after_borrow_1984.png` | row greyed out = "borrowed" | `Aigerim` → borrowed, borrower recorded (D4, D5 fixed) |

The look of the application is intentionally unchanged, so librarians need no retraining.
