"""Tests for scripts/qsirecon_full_spec.yaml — the QSIRecon spec the scheduler runs.

QSIRecon names a tractography node's SIFT2 outputs ``model-sift2_streamlineweights.csv``
and ``model-sift2_mu.txt`` with no tracking-algorithm entity (the ``.tck`` gets
``model-<algorithm>``, the SIFT2 files do not). Two SIFT2 tractography nodes that share a
``qsirecon_suffix`` therefore write the same files in the same
``qsirecon-<suffix>/`` folder, and one overwrites the other.
"""

from collections import Counter
from pathlib import Path

import yaml

SPEC = Path(__file__).resolve().parents[1] / "scripts" / "qsirecon_full_spec.yaml"


def _nodes():
    return yaml.safe_load(SPEC.read_text(encoding="utf-8"))["nodes"]


def _sift2_tractography_nodes():
    return [
        n for n in _nodes()
        if n.get("action") == "tractography" and n.get("parameters", {}).get("use_sift2")
    ]


def test_spec_has_sift2_on_both_tractography_nodes():
    names = {n["name"] for n in _sift2_tractography_nodes()}
    assert names == {"track_ifod2", "track_sdstream"}


def test_sift2_tractography_nodes_have_distinct_suffixes():
    counts = Counter(n["qsirecon_suffix"] for n in _sift2_tractography_nodes())
    shared = {s: c for s, c in counts.items() if c > 1}
    assert not shared, f"SIFT2 tractography nodes share a qsirecon_suffix: {shared}"


def test_suffixes_match_production_folders():
    """The suffixes the production runs already write: CSD in qsirecon-MRtrix3_act-HSVS,
    iFOD2 in qsirecon-MRtrix3_act-HSVS_prob, SD_Stream in qsirecon-MRtrix3_act-HSVS_det."""
    by_name = {n["name"]: n for n in _nodes()}
    assert by_name["msmt_csd"]["qsirecon_suffix"] == "MRtrix3_act-HSVS"
    assert by_name["track_ifod2"]["qsirecon_suffix"] == "MRtrix3_act-HSVS_prob"
    assert by_name["track_sdstream"]["qsirecon_suffix"] == "MRtrix3_act-HSVS_det"
