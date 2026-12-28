"""Check against a published crowd model: bodies 49 x 25 cm (SD 4 cm) packed at random, 7.2 per m2 (arXiv 2508.19865)."""
import numpy as np, simulate as s
for seed in range(3):
    rng = np.random.default_rng([1482, 99, seed]); L = W = 8.0
    w = .49 + .04 * np.clip(rng.normal(size=3000), -2, 2)
    X, k = s.scatter(rng, w + s.PAD, w * 25 / 49 + s.PAD, "stand", L, W); print(round(len(X) / L / W, 2))
