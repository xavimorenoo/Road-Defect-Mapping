from collections import defaultdict
from hashlib import sha256

from .labels import is_sample_id


def make_folds(samples: object, folds: int, seed: int) -> dict:
    if not isinstance(samples, list) or folds < 2:
        raise ValueError("Provide a JSON array of samples and at least two folds.")

    groups = defaultdict(list)
    seen = set()
    for row in samples:
        if not isinstance(row, dict) or not is_sample_id(row.get("id")) or not is_sample_id(row.get("group")):
            raise ValueError('Each sample must have an "id" and a "group" containing valid identifiers.')
        sample_id, group_id = row["id"], row["group"]
        if sample_id.casefold() in seen:
            raise ValueError("Sample identifiers must be unique, ignoring case.")
        seen.add(sample_id.casefold())
        groups[group_id.casefold()].append(sample_id)

    if len(groups) < folds:
        raise ValueError("The number of distinct groups must be at least the number of folds.")

    group_ids = sorted(
        groups,
        key=lambda group_id: (-len(groups[group_id]), sha256(f"{seed}:{group_id}".encode()).digest()),
    )

    partitions = [[] for _ in range(folds)]
    for group_id in group_ids:
        smallest = min(partitions, key=len)
        smallest.extend(sorted(groups[group_id]))

    all_ids = {sample for partition in partitions for sample in partition}
    return {
        "seed": seed,
        "folds": [
            {"fold": index, "train": sorted(all_ids - set(validation)), "validation": sorted(validation)}
            for index, validation in enumerate(partitions)
        ],
    }
