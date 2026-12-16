# Speed breaker starter dataset

All 8 supplied JPEGs are retained byte-for-byte in `user_originals/`. There are 6 distinct user scenes: user_03/user_06 are alternate resolutions of the same scene, and user_05/user_08 are identical. Uncertain or duplicate examples remain available in the repository but are excluded from fitting and metrics. See `sources.json` for original filenames and SHA-256 values.

36 additional road images are included from V S K P VARMA, *Speed Hump/Bump Dataset*, version 1 (2018), DOI [10.17632/xt5bjdhy5g.1](https://doi.org/10.17632/xt5bjdhy5g.1), [Mendeley Data](https://data.mendeley.com/datasets/xt5bjdhy5g/1). License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These images were converted to RGB, resized to a maximum 960 pixels, and JPEG encoded. Source and stored hashes are in `sources.json`; original contributor credit is retained here. This license applies to those dataset images, not to the supplied WhatsApp images, whose original authors/licenses are unknown. The repository's MIT license does not replace image or model licenses.

This is a **small exploratory dataset with provisional visual box annotations**, not a production benchmark. Boxes cover the visible speed hump/breaker surface. Expert review is needed, especially for distant road features. No depth or distance is inferred from the images.

`splits.json` records every selected box, scene group and exclusion. YOLO bounding-box labels use one class: `0: speed_breaker`.

| Split | Images | Purpose |
| --- | ---: | --- |
| train | 19 | First Mendeley road scene plus 4 supplied scenes |
| val | 7 | Separate Mendeley road scene |
| test | 1 | Separate supplied raised hump scene |
| review/excluded | 17 | Uncertain, unannotated or duplicate examples |

Nearby frames from each Mendeley road scene stay in the same split. The single test image and small validation scene cannot establish generalization or support a road-safety claim. More diverse positive scenes and verified hard negatives (flat crossings, shadows, repairs) are needed.

The three split text files reference `images/`; the matching labels live in `labels/`. The trainer resolves the dataset root at runtime so paths work after cloning on another machine.
