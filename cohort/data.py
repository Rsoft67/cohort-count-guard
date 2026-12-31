"""Invented patients, with a fixed seed."""
import random

VALUES = {
    "sex": ["F", "M"],
    "age_group": ["18-39", "40-59", "60-74", "75+"],
    "hospital": ["North", "Lake", "City", "Hill"],
    "diagnosis": ["asthma", "type 2 diabetes", "melanoma", "epilepsy", "gout", "rare disease A"],
}
WEIGHTS = {"sex": [51, 49], "age_group": [25, 30, 27, 18], "hospital": [15, 25, 45, 15],
           "diagnosis": [30, 38, 11, 10, 9, 2]}


def rows(n=3000, seed=1):
    rng = random.Random(seed)
    return [{f: rng.choices(VALUES[f], WEIGHTS[f])[0] for f in VALUES} for _ in range(n)]
