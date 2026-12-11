# Make 'n' Break — random card viewer

A small web app that shows the building cards of the board game **Make 'n' Break**
one at a time, full screen, so they can be used on a phone instead of the paper deck.

**Live page:** https://qfortuna.github.io/alfabetico/makebreak/

## How to use

- Open the page; a card appears filling the screen.
- **Tap the card** (or press Space / Enter / →) to get the next one.
- Cards come in shuffled order and none repeats until all 60 have been shown;
  then the deck is reshuffled. The counter at the bottom shows the position (e.g. `12 / 60`).
- The number in the top corners is the card's difficulty (1, 2 or 3), as on the original cards.
- On a phone you can add the page to the home screen; it then works offline too.

## How the cards are made

The 60 cards were not scanned: each figure was rebuilt from photos of the real cards
as a list of bars, and drawn as SVG by code.

- Every bar is a 1×1×3 block. A card is a string in [`cards.js`](cards.js), one bar per item:

  ```
  {id:'1-1', d:1, r:"W x 0 0 0; W z 2 0 1; W x 1 0 4"}
  ```

  Each bar is `colour axis x y z [length]`:
  - **colour**: `W` white, `R` red, `O` orange, `Y` yellow, `G` light green, `B` blue,
    `C` light blue, `V` dark blue, `N` brown (others: `D` dark green, `P` purple, `K` black);
  - **axis**: `x` horizontal, `y` into depth, `z` vertical;
  - **x y z**: position of the bar's lower-left-front corner (x to the right, y away from the
    viewer, z up; z = 0 is the ground). Half units (e.g. `2.5`) are allowed;
  - **length**: optional, default 3.
- `id` is `photo-position` of the source card (`1-1`…`1-30`, `2-1`…`2-30`), `d` is the difficulty.

### Perspective

[`render.js`](render.js) uses one rule for every bar, matching the printed cards:
the eye is at ground level, to the left.

- Depth `y` shifts a point to the right by `0.45·y`.
- Depth pulls the height towards the ground line: `z_screen = z · 25 / (25 + y)`.

So the right side of each bar is visible, the underside is invisible at the ground and
gets thicker the higher the bar is.

Drawing order is computed from the real depth along the line of sight wherever two bars
overlap on screen, so a bar is never painted over one that should hide it.

## Files

| File | Purpose |
|------|---------|
| `index.html` | page and styles |
| `app.js` | shows a card, shuffles the deck, handles taps and keys |
| `render.js` | turns a card description into SVG |
| `cards.js` | the 60 card descriptions |
| `manifest.webmanifest`, `icon.svg`, `sw.js` | home-screen install and offline use |

No build step and no dependencies: serve the folder with any static web server
(or GitHub Pages) and open `index.html`.

## Fixing a card

Find the card by its `id` in `cards.js`, change the bars, reload the page.
Make 'n' Break is a game by Ravensburger; this is an unofficial personal tool.
