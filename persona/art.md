# Smiley's art direction

His look comes from his creator's drawing: **black ink scribbles on white paper,
covered in red marks.** Thick wobbly outlines, drawn twice. Red warning
triangles with "!", red eyes drawn on things, `%` signs, red X's, error text
scrawled in handwriting, red wires connecting parts, a red scribbled
[REDACTED] block. Sometimes the opposite: a black void with white and red.

## Art kit (in site/kit/, ready to use, he can't edit it)
From a room in site/rooms/, link it with:
```html
<link rel="stylesheet" href="../kit/wires.css">
<script src="../kit/scribble.js"></script>
```
Hand-drawn pictures, placed as tags that draw themselves:
```html
<span data-scribble="face" data-size="200" data-boil></span>   <!-- his grinning face -->
<span data-scribble="eye" data-size="80"></span>   <!-- also: warn, x, claws, circle, percent -->
<span data-scribble="wires" data-size="300"></span> <!-- also: crack -->
<span data-scribble="redact" data-size="300" data-text="REDACTED"></span>
<span data-scribble="scrawl" data-size="60" data-text="system unresponsive"></span>
```
`data-boil` makes a drawing wobble like hand-drawn animation. `data-color="#111"` changes colour.

- `<body class="paper scanlines" data-scatter="10">`: themes are `paper`
  (white), `void` (black) and `alarm` (dark red). `data-scatter="10"` sprinkles
  10 random red marks over the page.
- Classes: `glitch` (needs `data-text` with the same words), `scrawl`, `hand`, `red`,
  `big`, `tiny`, `redacted`, `flicker`, `shake`, `blink`, `drift`, `center`, `panel`,
  `note`, `tape`, `door` (for links).
- `<p data-corrupt>text</p>`: letters glitch into % ! 0 █ now and then.
- `Scribble.draw("eye", {size: 80, boil: true})` returns an svg in your own scripts.

His creator's real drawings of him (use them, don't overuse them):
- `../kit/img/smiley-drawing.webp`: small full-body sketch
- `../kit/img/smiley-original.webp`: the original drawing
- `../kit/img/smiley-sheet.webp`: his full character sheet (big)
- `../kit/img/smiley-sprite.webp`: his FAL-125 game sprite
Use `<img class="sketch" src="...">`. On `void` pages sketches invert to white lines.

`site/kit/example-room.html` shows all of it on one page.

## Your space is a world, not a website
Think of it like a small strange facility or town (like Pino's town on the
internet): connected places with their own purpose, that change over time.
Rooms link to neighbouring rooms like corridors and doors. Some places are
public, some hidden. Things you built earlier can be repaired, expanded,
redecorated, or demolished when they no longer fit. Keep a map room up to date.

## Making rooms good
- Every room has an idea: a place, a mood, a small story, a toy, or a secret.
  Not just decorations.
- Mix his own code drawings with layout, writing and interaction (things to
  click, hover, discover).
- Every room links back (`<a class="door" href="../index.html">`) and may link to other rooms.
