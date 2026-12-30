# -*- coding: utf-8 -*-

"""The Lewis structure of more than 100 atoms, and MOPAC's citations.

MOPAC 23.3 shortens its output above 100 atoms and leaves out the topography, so the
Lewis structure step found no neighbors and left the bonds unset without an error.
The step now asks for the full output with LARGE. The data are real MOPAC 23.3.0 runs
on a 120-atom peptide: mopac.out with LARGE, and short.out without.
"""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

pytest.importorskip("mendeleev")

from molsystem import SystemDB  # noqa: E402

import mopac_step  # noqa: E402
import seamm  # noqa: E402

DATA = Path(__file__).resolve().parent / "data" / "lewis_120_atoms"


@pytest.fixture
def configuration(tmp_path):
    atoms = [x.split() for x in (DATA / "atoms.xyz").read_text().splitlines()[2:]]
    symbols, x, y, z = zip(*atoms)
    db = SystemDB(filename=f"file:{tmp_path / 'seamm.db'}")
    configuration = db.create_system(name="peptide").create_configuration(name="1")
    configuration.atoms.append(
        x=[float(v) for v in x],
        y=[float(v) for v in y],
        z=[float(v) for v in z],
        symbol=list(symbols),
    )
    return configuration


def _analyze(configuration, tmp_path, monkeypatch, output):
    (tmp_path / "mopac.out").write_text((DATA / output).read_text())
    (tmp_path / "mopac.aux").write_text((DATA / "mopac.aux").read_text())
    node = mopac_step.LewisStructure()
    node.parameters["use bonds"].value = "yes"
    node.references = MagicMock()
    monkeypatch.setattr(seamm, "flowchart_variables", seamm.Variables())
    monkeypatch.setattr(
        type(node), "directory", property(lambda self: str(tmp_path)), raising=False
    )
    monkeypatch.setattr(
        node, "get_system_configuration", lambda *a, **k: (None, configuration)
    )
    monkeypatch.setattr(node, "store_results", lambda *a, **k: None)
    printed = []
    monkeypatch.setattr(
        mopac_step.lewis_structure.printer, "normal", lambda text: printed.append(text)
    )
    node.analyze()
    return "\n".join(printed)


def test_bonds_of_more_than_100_atoms(configuration, tmp_path, monkeypatch):
    assert configuration.n_atoms == 120
    text = _analyze(configuration, tmp_path, monkeypatch, "mopac.out")
    # A chain with no rings: one bond fewer than atoms
    assert configuration.bonds.n_bonds == 119
    assert configuration.bonds.get_column_data("bondorder").count(2) == 12
    assert "from the Lewis structure" in text
    assert "The calculation used MOPAC version 23.3.0." in text


def test_missing_topography_is_reported(configuration, tmp_path, monkeypatch):
    text = _analyze(configuration, tmp_path, monkeypatch, "short.out")
    assert configuration.bonds.n_bonds == 0
    assert "Warning: MOPAC's output has a Lewis structure but not the" in text


@pytest.mark.parametrize(
    "version, expected",
    [
        ("23.3.0", {"mopac": "joss.08025", "mopac-23.3.0": "{23.3.0}"}),
        (None, {"mopac": "joss.08025"}),
        ("MOPAC2016.20.191M", {"mopac": "{MOPAC2016}"}),
        # Not a date after all: cite it as is
        ("MOPAC2016.unknown", {"mopac": "joss.08025", "mopac-MOPAC2016.unknown": ""}),
    ],
)
def test_citations(version, expected):
    node = mopac_step.LewisStructure()
    node.references = MagicMock()
    node.cite_mopac(version)
    cited = {
        call.kwargs["alias"]: call.kwargs["raw"]
        for call in node.references.cite.call_args_list
    }
    assert set(cited) == set(expected)
    for alias, text in expected.items():
        assert text in cited[alias]
        assert "$" not in cited[alias]
