# -*- coding: utf-8 -*-
"""A stale success.dat (phase 7)."""

from mopac_step.mopac import reuse_previous_run


def test_reuse_only_for_the_same_input(tmp_path):
    assert not reuse_previous_run(tmp_path, "PM7\n")  # never ran
    (tmp_path / "mopac.dat").write_text("PM7\nwater\n")
    (tmp_path / "success.dat").write_text("")
    assert reuse_previous_run(tmp_path, "PM7\nwater\n")
    assert not reuse_previous_run(tmp_path, "PM6\nwater\n")  # other input
    assert not (tmp_path / "success.dat").exists()  # the marker is gone
