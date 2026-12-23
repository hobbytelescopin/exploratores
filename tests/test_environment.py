"""Smoke test: the Python environment has every package the pipeline needs.

This is not astronomy code. It only checks that each library can be imported,
so a broken install fails loudly here instead of halfway through a pipeline run.
"""

import importlib
import sys

import pytest

REQUIRED_PACKAGES = [
    "roman_datamodels", "asdf", "astropy", "astroquery", "photutils",
    "fsspec", "aiohttp",  # needed to stream ASDF files from MAST
]


def test_python_version():
    # Must match .python-version and the Roman Research Nexus (Python 3.13.18).
    assert sys.version_info[:2] == (3, 13)


@pytest.mark.parametrize("name", REQUIRED_PACKAGES)
def test_package_imports(name):
    module = importlib.import_module(name)
    assert module.__version__  # every one of these reports a version string
