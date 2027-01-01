# The page

`../docs/index.html` is one file that loads nothing from other places. To make it again:

```
cd page
npm install three@0.188.0 esbuild
node build.mjs
```

- `sieve.js`: the spiral, the prime factors, and the currents, calculated like the circuit. `main.js`: the board in 3D, the light, hands, the music. `text.js`: all words, English and Japanese. `template.html`: the frame around it.
- `data.json` and the `.webp` pictures come from the board file: `hardware/tools/export_page.py`.
- `film.mjs` films the page frame by frame. The animation in the README was made that way.
- `sieve-hand.woff2`: letters of Gochi Hand (SIL Open Font License 1.1), under another name as the license asks.
