"""Look up a front end by name."""

from splatbench.sfm.colmap_sift import ColmapSift
from splatbench.sfm.hloc_learned import HlocSuperPointLightGlue

FRONTENDS = {
    ColmapSift.name: ColmapSift,
    HlocSuperPointLightGlue.name: HlocSuperPointLightGlue,
}


def get_frontend(name: str, cfg: dict):
    try:
        return FRONTENDS[name](cfg)
    except KeyError as e:
        raise ValueError(f"Unknown front end {name!r}; choose from {sorted(FRONTENDS)}") from e
