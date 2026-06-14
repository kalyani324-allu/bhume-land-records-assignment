"""
Worked end-to-end example — load → look → predict → score.

Run:
    python quickstart.py data/vadnerbhairav
    python quickstart.py data/malatavadi
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

from bhume import load, patch_for_plot, score, write_predictions
from bhume.baseline import global_median_shift
from bhume.geo import open_imagery

DEFAULT_VILLAGE = "data/vadnerbhairav"


def main(village_dir: str) -> None:
    village = load(village_dir)

    n_truth = 0 if village.example_truths is None else len(village.example_truths)

    print(f"Loaded {village.slug}")
    print(
        f"  {len(village.plots)} plots · {n_truth} example truths · "
        f'boundaries={"yes" if village.boundaries_path else "none"}'
    )

    # Optional preview image
    try:
        pn = village.plots.index[0]

        with open_imagery(village.imagery_path) as src:
            patch = patch_for_plot(src, village.plot(pn), pad_m=30)

        Image.fromarray(patch.image).save("patch_example.png")

        print(
            f"  image patch under plot {pn}: "
            f"{patch.image.shape} → saved patch_example.png"
        )

    except Exception as e:
        print(f"  Skipping patch preview: {e}")

    # Generate predictions
    preds = global_median_shift(village)

    out = write_predictions(
        Path(village_dir) / "predictions.geojson",
        preds,
    )

    print(f"  wrote {len(preds)} predictions → {out}")

    # Score against example truths
    print()
    print(score(preds, village))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_VILLAGE)
