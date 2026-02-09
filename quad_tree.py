
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple
import itertools


Range = Tuple[float, float]
Limits = Sequence[Range]


@dataclass
class QuadNode:
    movie_data: Dict[str, Any]
    children: Dict[str, "QuadNode"] = field(default_factory=dict)


class QuadTree:
    def __init__(self, dimensions: Optional[List[str]] = None):
        self.dimensions: List[str] = dimensions or ['year', 'popularity', 'vote_average', 'runtime']
        self.root: Optional[QuadNode] = None

    @staticmethod
    def _to_float(value: Any) -> Optional[float]:
        try:
            if value is None:
                return None
            return float(value)
        except Exception:
            return None

    def _filter_movies(self, movies_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        filtered: List[Dict[str, Any]] = []
        for m in movies_list:
            ok = True
            for d in self.dimensions:
                v = self._to_float(m.get(d, None))
                if v is None:
                    ok = False
                    break
            if ok:
                filtered.append(m)
        return filtered

    def build(self, movies_list: List[Dict[str, Any]], dimensions: Optional[List[str]] = None) -> None:
        if dimensions is not None:
            self.dimensions = dimensions

        data_list = self._filter_movies(movies_list)
        self.root = self._build_recursive(data_list)

    def _build_recursive(self, data_list: List[Dict[str, Any]]) -> Optional[QuadNode]:
        if not data_list:
            return None

        median_idx = len(data_list) // 2
        pivot = data_list[median_idx]
        remaining = data_list[:median_idx] + data_list[median_idx + 1:]

        node = QuadNode(movie_data=pivot)

        if not remaining:
            return node

        buckets: Dict[str, List[Dict[str, Any]]] = {}
        for m in remaining:
            key_bits = []
            for d in self.dimensions:
                key_bits.append("0" if float(m[d]) < float(pivot[d]) else "1")
            key = "".join(key_bits)
            buckets.setdefault(key, []).append(m)

        for key, bucket in buckets.items():
            child = self._build_recursive(bucket)
            if child is not None:
                node.children[key] = child

        return node

    def range_search(self, limits: Limits) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        self._search_recursive(self.root, limits, results)
        return results

    def search(self, limits: Limits) -> List[Dict[str, Any]]:
        return self.range_search(limits)

    def _search_recursive(self, node: Optional[QuadNode], limits: Limits, results: List[Dict[str, Any]]) -> None:
        if node is None:
            return

        vec = [float(node.movie_data[d]) for d in self.dimensions]

        inside = True
        for i, (lo, hi) in enumerate(limits):
            if not (lo <= vec[i] <= hi):
                inside = False
                break
        if inside:
            results.append(node.movie_data)

        possible_bits: List[List[str]] = []
        for i in range(len(self.dimensions)):
            lo, hi = limits[i]
            pivot_val = vec[i]
            bits: List[str] = []
            if lo < pivot_val:
                bits.append("0")
            if hi >= pivot_val:
                bits.append("1")
            possible_bits.append(bits if bits else ["0", "1"])  # safety

        valid_keys = ("".join(p) for p in itertools.product(*possible_bits))
        for key in valid_keys:
            child = node.children.get(key)
            if child is not None:
                self._search_recursive(child, limits, results)
