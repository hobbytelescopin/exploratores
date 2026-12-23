"""Tests for exploratores.access.

Offline tests always run. Tests marked ``network`` talk to MAST and are
skipped by default; run them with ``uv run pytest -m network``.

Expected values come from the MAST metadata query of 2026-12-22, recorded in
docs/roman-data-notes.md (Fornax A section).
"""

import pytest

from exploratores.access import find_skycell_coadds, open_coadd, parse_product_name

# The mosaic that holds the centre of NGC 1316 (Fornax A), filter F158.
FORNAX_F158 = "r01060_p_v01001001003001_052m38x64y60_f158"


# ---------- offline ----------

def test_parse_coadd_name():
    parts = parse_product_name(FORNAX_F158 + "_coadd.asdf")
    assert parts == {
        "program": 1060,
        "stage": "prompt",
        "subset": "v01001001003001",
        "skycell": "052m38x64y60",
        "filter": "F158",
        "suffix": "coadd",
        "ext": "asdf",
    }


def test_parse_catalog_name():
    parts = parse_product_name(FORNAX_F158 + "_cat.parquet")
    assert (parts["suffix"], parts["ext"], parts["filter"]) == ("cat", "parquet", "F158")


def test_parse_release_name_without_filter():
    # Data-release L4 products omit the filter part of the name.
    parts = parse_product_name("r00186_r1_v01004007001012_10m6x2y50_cat.parquet")
    assert parts["stage"] == "r1"
    assert parts["filter"] is None


@pytest.mark.parametrize("bad", [
    "r0106001001001003001_0001_wfi10_f158_cal.asdf",  # an L2 detector file
    "fornax.asdf",
    "",
])
def test_parse_rejects_other_names(bad):
    with pytest.raises(ValueError):
        parse_product_name(bad)


# ---------- network (MAST) ----------

@pytest.mark.network
def test_find_fornax_f158_mosaics():
    rows = find_skycell_coadds("NGC 1316", "F158")
    assert len(rows) > 0
    assert set(rows["program"]) == {1060}
    assert set(rows["optical_element"].astype(str)) == {"F158"}
    assert rows[0]["fileSetName"] == FORNAX_F158  # nearest mosaic to the centre


@pytest.mark.network
def test_open_fornax_f158_metadata():
    with open_coadd(FORNAX_F158) as model:
        meta = model.meta
        assert meta.observation.program == 1060
        assert meta.instrument.name == "WFI"
        assert meta.instrument.optical_element == "F158"
        assert meta.wcsinfo.skycell_name == "052m38x64y60"
        assert meta.product_type == "p_visit_coadd"
        # The shape comes from the file's header, so the pixels are not fetched.
        assert model.data.shape == (5000, 5000)
