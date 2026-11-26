# Smooth Deck List

Anki add-on: **Shift+click** (select a deck) and **+/−** (expand/collapse subdecks) on the main screen update the deck list in place, with no full page redraw: no delay, no flicker, no scroll jump.

- In Anki, both actions run a collection operation, and after it the whole main screen is rebuilt: the deck tree is recounted, the page reloads, and every add-on on it (heatmap, deck sizes…) renders again. Clicks made during the reload are lost.
- With this add-on, subdecks are always rendered, and those of collapsed decks are hidden. +/− only shows or hides rows; the new state is saved silently (`decks.set_collapsed`).
- Shift+mouse-down anywhere on a row, including the deck name, selects the deck immediately (`decks.set_current`) and does not select text.
- Opening a deck, the gear menu and drag-and-drop work as in Anki.

Works together with Deck Size Column, Deck List Column Headers and Wrap Long Deck Names: they process hidden rows during rendering too.

`run_tests.bat` runs the tests, `build.bat` builds `dist/smooth_deck_list.ankiaddon`. Tested with Anki 26.09.

## RU
Shift+клик (выделить колоду) и +/− (раскрыть подколоды) на главном экране меняют список на месте, без перерисовки всей страницы: без задержки, дёрганья и прыжка прокрутки. Подколоды рисуются всегда, у свёрнутых — скрыты; состояние тихо пишется в коллекцию.

## License
MIT
