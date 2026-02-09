"""
KD-Tree implementation adapted to work with your project's `main.py`.

Key compatibility goals:
- Build from `movies_list` (list of dicts), like your RangeTree/RTree code.
- Use the same 4 dimensions and same `limits` format as your RangeTree:
    limits = [(year_min, year_max), (pop_min, pop_max), (vote_min, vote_max), (runtime_min, runtime_max)]
- Provide `search(limits)` method (and keep `range_search` alias).

Expected movie dict keys (at minimum):
- 'id' (int/str convertible to int)
- 'year', 'popularity', 'vote_average', 'runtime' (numbers / numeric strings)
Other keys are preserved and returned in results.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple


Range = Tuple[float, float]
Limits = Sequence[Range]


@dataclass
class KDNode:
    movie_data: Dict[str, Any]
    axis: int
    left: Optional["KDNode"] = None
    right: Optional["KDNode"] = None


class KDTree:
    def __init__(self, dimensions: Optional[List[str]] = None):
        # Match your project's dimension order
        self.dimensions: List[str] = dimensions or ['year', 'popularity', 'vote_average', 'runtime']
        self.root: Optional[KDNode] = None

    @staticmethod
    def _to_float(value: Any) -> Optional[float]:
        try:
            if value is None:
                return None
            return float(value)
        except Exception:
            return None

    def _filter_movies(self, movies_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Keep only movies that have all required numeric dimensions."""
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
        """
        Build KD-Tree from your movies list.
        - movies_list: list of dicts (as in your project)
        - dimensions: optional override of dimension keys (defaults to your 4 dims order)
        """
        if dimensions is not None:
            self.dimensions = dimensions

        data_list = self._filter_movies(movies_list)
        self.root = self._build_recursive(data_list, depth=0)

    def _build_recursive(self, data_list: List[Dict[str, Any]], depth: int) -> Optional[KDNode]:
        if not data_list:
            return None

        k = len(self.dimensions)
        axis = depth % k
        axis_name = self.dimensions[axis]

        # Sort by axis (numeric)
        data_list.sort(key=lambda x: float(x[axis_name]))
        median_idx = len(data_list) // 2

        return KDNode(
            movie_data=data_list[median_idx],
            axis=axis,
            left=self._build_recursive(data_list[:median_idx], depth + 1),
            right=self._build_recursive(data_list[median_idx + 1:], depth + 1),
        )

    def range_search(self, limits: Limits) -> List[Dict[str, Any]]:
        """
        Range query.
        limits: [(min_year,max_year), (min_pop,max_pop), (min_vote,max_vote), (min_runtime,max_runtime)]
        """
        results: List[Dict[str, Any]] = []
        self._search_recursive(self.root, limits, results)
        return results

    # Alias for your main-style naming (like RTree.search / RangeTree.query)
    def search(self, limits: Limits) -> List[Dict[str, Any]]:
        return self.range_search(limits)

    def _search_recursive(self, node: Optional[KDNode], limits: Limits, results: List[Dict[str, Any]]) -> None:
        if node is None:
            return

        # Build vector in the same dimension order
        vec = [float(node.movie_data[d]) for d in self.dimensions]

        # Check containment
        inside = True
        for i, (lo, hi) in enumerate(limits):
            if not (lo <= vec[i] <= hi):
                inside = False
                break
        if inside:
            results.append(node.movie_data)

        axis = node.axis
        lo, hi = limits[axis]
        node_val = vec[axis]

        # Explore relevant branches
        if lo <= node_val:
            self._search_recursive(node.left, limits, results)
        if hi >= node_val:
            self._search_recursive(node.right, limits, results)
