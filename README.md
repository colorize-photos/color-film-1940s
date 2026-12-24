---
license: other
license_name: public-domain
license_link: https://www.loc.gov/pictures/item/93845501/
pretty_name: Color Film 1939-1943, a colorization test set
language:
  - en
task_categories:
  - image-to-image
tags:
  - colorization
  - image-colorization
  - photo-restoration
  - old-photos
  - benchmark
  - public-domain
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files:
      - split: test
        path:
          - metadata.csv
          - color/*
          - gray/*
---

# Color Film 1939–1943: a colorization test set with real answers

Nobody can check the colors an AI gives to a true black and white photo, because the real ones were never recorded. This set gets around that: **60 photos shot on color film between 1939 and 1943**, each with a gray copy made from it. Colorize the gray copy, then compare the result with the film.

![Four photos from the set: the gray copy on the left, the color film on the right](docs/pairs.jpg)

The pictures show what people bring to a colorizer: families, children, shop fronts, farms and food, with the clothes, paint and film of that time. They were taken for the U.S. Farm Security Administration and come from the Library of Congress collection.

## Use it

Browse all 60 pairs in the [viewer on Hugging Face](https://huggingface.co/datasets/colorize-photos/color-film-1940s), or load them from there:

```python
from datasets import load_dataset

photos = load_dataset("colorize-photos/color-film-1940s", split="test")
photos[0]["gray"]    # what your model gets
photos[0]["image"]   # the color film
```

To score a model, clone this repository and point the script at a folder with one colorized picture per photo, named like the file in `gray/`:

```bash
git clone https://github.com/colorize-photos/color-film-1940s
cd color-film-1940s
python evaluate.py my-results/
```

The script needs only Pillow and NumPy.

## What is measured

| Number | Meaning | Best |
| --- | --- | --- |
| Color error | Mean distance to the film in the a\* and b\* channels of CIELAB | 0 |
| Strength | How colorful the result is next to the film: below 1 is duller, above 1 is stronger | 1 |
| Lightness | Mean change in L\*; a colorizer should not repaint the photo | 0 |

## Scores so far

| Model | Color error | Strength | Lightness |
| --- | --- | --- | --- |
| DDColor (large) | 14.6 | 1.21 | 0.5 |
| Gray copy, left as it is | 15.0 | 0.00 | 0.4 |
| The same light brown tint on every photo | 12.3 | 0.82 | 0.1 |

The last two rows use no AI. They show what a useful model has to beat. The brown tint is the average color of the 60 film photos, so it has seen the answers; no model has.

![Three photos: the gray copy on the left, the colors DDColor chose in the middle, the color film on the right](docs/ddcolor.jpg)

DDColor is closer to the film than the gray copy on 32 of 60 photos, and the flat brown tint has a lower error than both. The pictures show why:

- **The guesses are often wrong for anything people paint or dye.** A gray-green house comes out orange and a pink dress comes out blue. Skin and blue sky usually look right.
- **DDColor paints strong colors,** on average 1.2 times as colorful as the film. A strong wrong color costs more than no color.
- **The film itself leans yellow or brown** in 49 of the 60 photos, and a flat tint copies that for free.

So a lower color error does not always mean a better picture. Always report the strength next to the error, and look at the photos.

How it was run: [`piddnad/ddcolor`](https://replicate.com/piddnad/ddcolor) on Replicate, version `ca494ba1`, `model_size` set to `large`, the files in `gray/` as input, no retouching, December 2026. The score of every photo is in [`results/ddcolor.json`](results/ddcolor.json). DDColor is also the model behind our own colorizer.

Tested another model? Open an issue with the file that `python evaluate.py my-results/ --json scores.json` writes, and we will add it to the table.

## What is in it

| Category | Shows | Photos |
| --- | --- | --- |
| `portrait` | One or two people | 14 |
| `group` | Families, children and crowds | 16 |
| `street` | Shops, streets and buildings | 16 |
| `land` | Farms, animals and landscapes | 10 |
| `things` | Food, objects and close views | 4 |

`metadata.csv` has one row per photo:

| Column | Content |
| --- | --- |
| `file_name`, `gray_file_name` | The color film (JPG) and its gray copy (PNG), up to 1024 pixels on the long side |
| `id` | The Library of Congress number of the photo, such as `1a34169` |
| `category` | `portrait`, `group`, `street`, `land` or `things` |
| `title`, `photographer`, `year` | From the archive's description |
| `width`, `height` | Size of both files in pixels |
| `rights` | The rights statement on the source page |
| `source` | The page the scan was taken from |

## How it was made

1. Scans marked as public domain were picked by hand from the Farm Security Administration color photographs on Wikimedia Commons.
2. The dark film edge was cut off and larger scans were reduced to 1024 pixels.
3. The gray copy is the plain luma of the color file. Nothing else was changed: no color correction, no sharpening, no dust removal.

## Limits

- **The film is not the truth either.** Color film of that time has its own cast, some slides have faded, and the scans add their own. It is a much better reference than none.
- **A gray copy is not a 1940s black and white photo.** Films of that time saw red and blue differently, and old prints have scratches and fading that these do not.
- **It is small and shows mostly the rural United States and the Caribbean.** Use it to compare models, not to train one.
- **The photos have been online for years,** so a model may have seen some of them in training.
- Titles follow the archive and use the wording of the time.

## Rights

Every photo here is marked as public domain on Wikimedia Commons, on the page linked in `source`. The Library of Congress lists [no known restrictions on publication for most images](https://www.loc.gov/pictures/item/93845501/) of this collection. The people in the photos may still have rights of their own, so think before you use a face in advertising. `evaluate.py` is free to use under the MIT license.

## Cite it

```bibtex
@misc{colorizephotos2026colorfilm,
  title  = {Color Film 1939--1943: a colorization test set with real answers},
  author = {{Colorize Photos}},
  year   = {2026},
  url    = {https://huggingface.co/datasets/colorize-photos/color-film-1940s}
}
```

## Credits

Photographs: Russell Lee, Jack Delano, Arthur Rothstein, Marion Post Wolcott, Charles Fenno Jacobs, John Vachon and Louise Rosskam. The photographers of 4 photos are not recorded. Farm Security Administration / Office of War Information, Library of Congress, Prints & Photographs Division.

Put together by [Colorize Photos](https://colorize.photos), an online tool that adds color to black and white photos. We use the same idea to show [where our own tool gets colors right and wrong](https://colorize.photos/blog/ai-colorization-accuracy).
