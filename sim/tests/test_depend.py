import numpy as np
from conftest import tiny_world

from songsong.depend import sole_server_pop


def test_sole_server_pop():
    cmap, _ = tiny_world()
    # ô 0 (100) có 2 trạm; ô 1 (50) chỉ trạm 0; ô 2 (0 người) chỉ trạm 2
    assert sole_server_pop(cmap).tolist() == [50.0, 0.0, 0.0]
