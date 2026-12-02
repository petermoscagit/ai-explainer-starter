# Deck template

`deck.html` is one self-contained HTML file: open it in a browser to present; capture it to make a video. Playbook:
`../../SLIDES-AND-VIDEO.md`. The comment at the top of `deck.html` lists every convention.

## Start a deck

```sh
mkdir -p <project>/deck && cp deck.html <project>/deck/index.html
# photos go in <project>/deck/img/
```

Replace the eight sample slides. They show each layout: title, statement, points that build, cards with one
spotlighted, a question whose answer appears on its step, a process that builds, a photo slide, and an end slide. The
photo slide points at `img/photo.jpg`; add a picture there or change the path.

To change the look, edit the CSS variables at the top of the style block (colors, fonts, background). For a background
picture, set `--bgimg` to `url("brand/gradient.png")` and put the file in `<project>/deck/brand/`. The end slide shows
`brand/logo.svg` if you add one and shows nothing if you don't.

## Conventions

| Attribute or element | Does |
|---|---|
| `<section class="slide" data-layout="...">` | One slide. Layouts: title, statement, points, cards (`style="--n:4"`), split, steps, photo (`style="--photo:url('img/x.jpg')"`), quote, end |
| `data-step="n"` | Hidden until build step n |
| `data-reveal="ghost"` | On a slide: not-yet-spoken steps show faintly instead of hidden (a process; never an answer) |
| `data-focus="n"` | At step n this element is full strength and the slide's other `data-focus` elements dim to 25% |
| `data-cue="word"` | On a slide or stepped element: the spoken word where it should appear in the video |
| `<aside class="notes">` | The narration for the slide (press N to show it while presenting) |
| `<h1><em>first part</em>second part</h1>` | Two-tone headline, accent part first |

## Check and capture

- `.../deck.html?capture&check` runs the layout check on every state and writes `DECK-CHECK` (problems) and `DECK-STATES`
  (every state with its cue and notes) into the page; read it with `chrome --headless=new --dump-dom`.
- `.../deck.html?capture#3.2` shows slide 3 at step 2 at 1920x1080 with no chrome, ready for a screenshot.
- In a browser console: `deck.go(2, 1)`, `deck.check()`, `deck.states()` (slides are 0-based there).
