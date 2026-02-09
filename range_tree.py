import sys

sys.setrecursionlimit(30000)

class RangeNode:
    def __init__(self, key, data):
        self.key = key
        self.data = data
        self.left = None
        self.right = None
        self.next_dim_tree = None

class RangeTree:
    def __init__(self, points, depth=0):
        self.dims = ['year', 'popularity', 'vote_average', 'runtime']
        self.root = self.build(points, depth)

    def build(self, points, depth):
        if not points or depth >= len(self.dims):
            return None

        current_dim = self.dims[depth]
        points.sort(key=lambda x: x[current_dim])
        mid = len(points) // 2
        
        node = RangeNode(points[mid][current_dim], points[mid])
        node.left = self.build(points[:mid], depth)
        node.right = self.build(points[mid+1:], depth)

        if depth + 1 < len(self.dims):
            node.next_dim_tree = RangeTree(points, depth + 1)
            
        return node

    def query(self, node, limits, depth=0):
        if node is None:
            return []

        (low, high) = limits[depth]
        val = node.key
        results = []

        if val >= low:
            results.extend(self.query(node.left, limits, depth))

        if low <= val <= high:
            if depth == len(self.dims) - 1:
                m = node.data
                if (limits[0][0] <= m['year'] <= limits[0][1] and
                    limits[1][0] <= m['popularity'] <= limits[1][1] and
                    limits[2][0] <= m['vote_average'] <= limits[2][1] and
                    limits[3][0] <= m['runtime'] <= limits[3][1]):
                    results.append(m)
            else:
                if node.next_dim_tree:
                    results.extend(node.next_dim_tree.query(node.next_dim_tree.root, limits, depth + 1))

        if val <= high:
            results.extend(self.query(node.right, limits, depth))
            
        return results