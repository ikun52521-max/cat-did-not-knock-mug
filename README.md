# Cat Did Not Knock Mug

![make.fun](https://img.shields.io/badge/make.fun-cat--did--not--knock--mug-blue)

A picture entry for the make.fun competition "The Cat Clearly Did Not Knock
Over That Mug". Running `main.py` renders a square 1024x1024 PNG of a wide-eyed
orange tabby sitting innocently beside a toppled teal mug, its coffee spilled
and paw prints leading away, to `/output/entry.png`.

The renderer is a small scanline rasteriser with a minimal PNG encoder,
standard library only (no Pillow), supersampled 2x and box-downsampled.

## Run

```sh
python3 main.py
```

MIT licensed.
