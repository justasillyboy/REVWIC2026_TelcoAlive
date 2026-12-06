import numpy as np

from songsong.data.population import cluster_settlements


def test_cells_within_link_distance_share_a_cluster():
    # two cells ~100 m apart, one ~5 km away
    lonlat = np.array([[104.300, 22.200], [104.301, 22.200], [104.350, 22.200]])
    labels = cluster_settlements(lonlat, link_m=500)
    assert labels[0] == labels[1] != labels[2]


def test_cluster_labels_are_dense_from_zero():
    lonlat = np.array([[104.30, 22.2], [104.40, 22.2], [104.50, 22.2]])
    assert sorted(set(cluster_settlements(lonlat, link_m=500).tolist())) == [0, 1, 2]
