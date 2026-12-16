"""Minimal FAISS stub for testing on Python versions without faiss-cpu wheels.

Implements the exact API surface used by memory_server.py:
  IndexFlatL2 / IndexIVFFlat / IndexIDMap / METRIC_L2 / write_index / read_index
Search is brute-force L2 via numpy — correct results, no ANN speedup.
"""
import pickle

import numpy as np

METRIC_L2 = 1


class Index:
    """Base type used in annotations of memory_server.py."""


class _FlatBase(Index):
    def __init__(self, d):
        self.d = d
        self._vectors = np.zeros((0, d), dtype=np.float32)
        self._ids = np.zeros((0,), dtype=np.int64)

    @property
    def ntotal(self):
        return int(self._ids.shape[0])

    @property
    def is_trained(self):
        return True

    def train(self, x):
        pass

    def add(self, x):
        x = np.asarray(x, dtype=np.float32)
        self.add_with_ids(x, np.arange(len(x), dtype=np.int64))

    def add_with_ids(self, x, ids):
        x = np.asarray(x, dtype=np.float32).reshape(-1, self.d)
        ids = np.asarray(ids, dtype=np.int64).reshape(-1)
        if len(x) != len(ids):
            raise ValueError(f"add_with_ids: {len(x)} vectors vs {len(ids)} ids")
        self._vectors = np.vstack([self._vectors, x])
        self._ids = np.concatenate([self._ids, ids])

    def remove_ids(self, ids):
        ids = np.asarray(ids, dtype=np.int64).reshape(-1)
        mask = ~np.isin(self._ids, ids)
        removed = int((~mask).sum())
        self._vectors = self._vectors[mask]
        self._ids = self._ids[mask]
        return removed

    def reset(self):
        self._vectors = np.zeros((0, self.d), dtype=np.float32)
        self._ids = np.zeros((0,), dtype=np.int64)

    def search(self, queries, k):
        queries = np.asarray(queries, dtype=np.float32).reshape(-1, self.d)
        n = len(queries)
        k = max(1, min(k, self.ntotal)) if self.ntotal else k
        dist = np.full((n, k), np.inf, dtype=np.float32)
        idx = np.full((n, k), -1, dtype=np.int64)
        if self.ntotal == 0:
            return dist, idx
        # brute-force L2
        d2 = ((queries[:, None, :] - self._vectors[None, :, :]) ** 2).sum(-1)
        order = np.argsort(d2, axis=1)[:, :k]
        for i in range(n):
            for j, col in enumerate(order[i]):
                if col < 0:
                    continue
                dist[i, j] = d2[i, col]
                idx[i, j] = self._ids[col]
        return dist, idx

    def __getstate__(self):
        return {"d": self.d, "vectors": self._vectors, "ids": self._ids}

    def __setstate__(self, state):
        self.d = state["d"]
        self._vectors = state["vectors"]
        self._ids = state["ids"]


class IndexFlatL2(_FlatBase):
    pass


class IndexIVFFlat(_FlatBase):
    def __init__(self, quantizer, d, nlist, metric=METRIC_L2):
        super().__init__(d)
        self.quantizer = quantizer
        self.nlist = nlist
        self.metric_type = metric


class IndexIDMap(Index):
    def __init__(self, sub_index):
        self.sub = sub_index

    @property
    def ntotal(self):
        return self.sub.ntotal

    @property
    def is_trained(self):
        return getattr(self.sub, "is_trained", True)

    def train(self, x):
        self.sub.train(x)

    def add(self, x):
        self.sub.add(x)

    def add_with_ids(self, x, ids):
        self.sub.add_with_ids(x, ids)

    def remove_ids(self, ids):
        return self.sub.remove_ids(ids)

    def reset(self):
        self.sub.reset()

    def search(self, queries, k):
        return self.sub.search(queries, k)

    def __getstate__(self):
        return {"sub": self.sub}


def write_index(index, path):
    with open(path, "wb") as f:
        pickle.dump(index, f)


def read_index(path):
    with open(path, "rb") as f:
        return pickle.load(f)
