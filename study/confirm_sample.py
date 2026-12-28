"""Draw the test codes a physician confirms, equally from rejected and accepted codes."""
import logging
from collections import defaultdict
from dataclasses import dataclass
from typing import NamedTuple, Optional

import numpy as np
import pandas as pd

from study.final import natural_errors, semantic_plants

logger = logging.getLogger(__name__)
N_CHARTS = 120


class Stratum(NamedTuple):
    """Where a code was drawn from. `rejected` is None for codes drawn without regard to it."""

    kind: str
    group: str
    rejected: Optional[bool]


@dataclass(frozen=True)
class Planned:
    """Codes per stratum: per error class and verdict, per model and verdict, and human-assigned."""

    planted: int
    natural: int
    reference: int


PLANNED = Planned(planted=15, natural=45, reference=40)


@dataclass(frozen=True)
class Draw:
    """One code to judge, with every stratum that drew it. The reviewer never sees the strata."""

    chart_id: str
    code: str
    strata: tuple[Stratum, ...]


def _pools(codes: pd.DataFrame) -> dict[Stratum, pd.DataFrame]:
    pools: dict[Stratum, pd.DataFrame] = {}
    for kind, frame in (("planted", semantic_plants(codes)), ("natural", natural_errors(codes))):
        for (group, rejected), part in frame.groupby(["group", "V3"]):
            pools[Stratum(kind, str(group), bool(rejected))] = part
    reference = codes[codes["kind"] == "reference"]
    if len(reference):
        pools[Stratum("reference", "reference", None)] = reference
    return pools


def draw_sample(codes: pd.DataFrame, n_charts: int, planned: Planned, seed: int) -> list[Draw]:
    """Return the drawn codes, records in random order and codes of a record together.

    A stratum with too few codes gives all it has; it is not filled from another one.
    """
    rng = np.random.default_rng(seed)
    charts = rng.choice(sorted(codes["chart_id"].unique()), n_charts, replace=False)
    found: dict[tuple[str, str], list[Stratum]] = defaultdict(list)
    for stratum, pool in sorted(_pools(codes[codes["chart_id"].isin(charts)]).items(),
                                key=lambda pair: str(pair[0])):
        wanted = int(getattr(planned, stratum.kind))
        rows = pool.sort_values(["chart_id", "code"])
        if len(rows) < wanted:
            logger.info("%s: only %d of %d codes", stratum, len(rows), wanted)
        for i in rng.choice(len(rows), min(wanted, len(rows)), replace=False):
            row = rows.iloc[int(i)]
            found[(str(row["chart_id"]), str(row["code"]))].append(stratum)
    place = {str(chart): i for i, chart in enumerate(charts)}
    keys = [sorted(found)[i] for i in rng.permutation(len(found))]
    return [Draw(key[0], key[1], tuple(found[key])) for key in sorted(keys, key=lambda k: place[k[0]])]
