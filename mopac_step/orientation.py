# -*- coding: utf-8 -*-

"""Turn MOPAC's results for a crystal to the orientation of SEAMM's cell.

SEAMM keeps the lengths and angles of a cell, so it is always in the standard
orientation: a along x, and b in the xy plane. MOPAC starts there, but when it optimizes
the lattice vectors, every component of them can change, and so they turn as well. The
coordinates, gradients and stress are in MOPAC's orientation, and do not fit the cell
until they are turned back.
"""

from molsystem import Cell
import numpy as np


def turn_to_cell(data):
    """Turn the results in place to the standard orientation of the final cell.

    Parameters
    ----------
    data : dict
        The data from the AUX file. The final coordinates (``ATOM_X_OPT``, or the last
        of ``ATOM_X_UPDATED``), lattice vectors, gradients and stress are changed.

    Returns
    -------
    numpy.ndarray
        The 3x3 rotation for row vectors, the identity if there is no cell.
    """
    if "TRANS_VECTS" in data:
        vectors = data["TRANS_VECTS"]
    elif "TRANS_VECTS_UPDATED" in data:
        vectors = data["TRANS_VECTS_UPDATED"][-1]
    else:
        return np.eye(3)
    vectors = np.array(vectors, dtype=float)
    if vectors.size != 9:
        # A polymer or layer
        return np.eye(3)

    cell = Cell(1, 1, 1, 90, 90, 90)
    R = cell.from_vectors(vectors.reshape(3, 3))
    if np.array_equal(R, np.eye(3)):
        return R

    def turn(values):
        return (np.array(values, dtype=float).reshape(-1, 3) @ R).ravel().tolist()

    for key in ("TRANS_VECTS", "ATOM_X_OPT", "GRADIENTS"):
        if key in data:
            data[key] = turn(data[key])
    for key in ("TRANS_VECTS_UPDATED", "ATOM_X_UPDATED"):
        if key in data:
            data[key] = [*data[key][:-1], turn(data[key][-1])]
    if "VOIGT_STRESS" in data:
        xx, yy, zz, yz, xz, xy = [float(v) for v in data["VOIGT_STRESS"]]
        S = R.T @ np.array([[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]]) @ R
        ij = ((0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1))
        data["VOIGT_STRESS"] = [float(S[i, j]) for i, j in ij]
    return R
