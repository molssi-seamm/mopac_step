"""MOPAC turns the cell as it optimizes it, and the results must be turned back."""

from molsystem import Cell
import numpy as np
import pytest

from mopac_step.orientation import turn_to_cell

PARAMETERS = (10.4, 10.7, 10.2, 89.7, 88.5, 92.7)
UVW = np.array([[0.05, 0.1, 0.15], [0.4, 0.55, 0.3], [0.7, 0.2, 0.8]])
GRADIENTS = np.array([[0.1, -0.2, 0.3], [-0.4, 0.5, 0.6], [0.7, -0.8, 0.9]])
STRESS = np.array([[1.0, 0.6, 0.5], [0.6, 2.0, 0.4], [0.5, 0.4, 3.0]])
AXIS = np.array([1, 2, 3]) / np.sqrt(14)
K = np.cross(np.eye(3), AXIS)
TURN = np.eye(3) + np.sin(0.12) * K + (1 - np.cos(0.12)) * K @ K


def results(turn, updated=False):
    """The data as read from the AUX file, turned by a rotation."""
    vectors = Cell(*PARAMETERS).vectors(as_array=True)
    S = turn.T @ STRESS @ turn
    vectors, xyz = vectors @ turn, UVW @ vectors @ turn
    data = {
        # The gradients of the lattice vectors follow those of the atoms
        "GRADIENTS": (np.vstack((GRADIENTS, GRADIENTS)) @ turn).ravel().tolist(),
        "VOIGT_STRESS": S[[0, 1, 2, 1, 0, 0], [0, 1, 2, 2, 2, 1]].tolist(),
    }
    if updated:
        data["TRANS_VECTS_UPDATED"] = [[1.0] * 9, vectors.ravel().tolist()]
        data["ATOM_X_UPDATED"] = [[2.0] * 9, xyz.ravel().tolist()]
    else:
        data["TRANS_VECTS"] = vectors.ravel().tolist()
        data["ATOM_X_OPT"] = xyz.ravel().tolist()
    return data


@pytest.mark.parametrize("updated", [False, True])
def test_everything_is_turned(updated):
    data = results(TURN, updated)
    R = turn_to_cell(data)
    assert np.allclose(R, TURN.T)

    vectors = data["TRANS_VECTS_UPDATED"][-1] if updated else data["TRANS_VECTS"]
    xyz = data["ATOM_X_UPDATED"][-1] if updated else data["ATOM_X_OPT"]
    cell = Cell(*PARAMETERS)
    assert np.allclose(vectors, np.ravel(cell.vectors()), atol=1.0e-5)
    assert np.allclose(cell.to_fractionals(np.reshape(xyz, (-1, 3))), UVW, atol=1.0e-5)
    assert np.allclose(data["GRADIENTS"], np.ravel((GRADIENTS, GRADIENTS)))
    assert np.allclose(data["VOIGT_STRESS"], [1.0, 2.0, 3.0, 0.4, 0.5, 0.6])
    if updated:
        # Only the last geometry is used, so only it is turned
        assert data["ATOM_X_UPDATED"][0] == [2.0] * 9


def test_nothing_changes_if_not_turned():
    data = results(np.eye(3))
    copy = {key: list(value) for key, value in data.items()}
    assert np.array_equal(turn_to_cell(data), np.eye(3))
    assert data == copy


@pytest.mark.parametrize("data", [{}, {"TRANS_VECTS": [1.0, 0.0, 0.0]}])
def test_no_cell(data):
    assert np.array_equal(turn_to_cell(data), np.eye(3))
