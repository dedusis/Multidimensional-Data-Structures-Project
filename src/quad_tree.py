import numpy as np
import itertools

class QuadNode:
    def __init__(self, movie_data, children=None):
        self.movie_data = movie_data # the movie that acts as the divider
        self.children = children if children else {} # Dictionary of quadrants

class QuadTree:
    def __init__(self):
        self.root = None
        self.dimensions = None
    
    def build(self, df, dimensions):
        self.dimensions = dimensions
        data_list = df.to_dict('records')
        self.root = self._build_recursive(data_list)
        print("Quadtree built successfuly.")

    def _build_recursive(self, data_list):
        if not data_list:
            return None

        #1. Select the median movies as the pivot (central point)
        #While standard Quadtrees often take the first element,
        #using the median helps maintain a more balanced structure.
        median_idx = len(data_list) // 2
        pivot = data_list[median_idx]
        remaining_data = data_list[:median_idx] + data_list[median_idx + 1:]

        node = QuadNode(movie_data = pivot)

        if not remaining_data:
            return node

        #2. Divide the remaining data into "quadrants" (buckets)
        #Since we have 5 dimensions, we use a bit-string 
        #as a key to determine which of the 2^k subtrees a movie belongs to.
        buckets = {}
        for movie in remaining_data:
            quad_key = ""
            for dim in self.dimensions:
                #0 if value is less than pivot, 1 if greater ro equal
                if movie[dim] < pivot[dim]:
                    quad_key += "0"
                else:
                    quad_key += "1"

            if quad_key not in buckets:
                buckets[quad_key] = []
            buckets[quad_key].append(movie)

        #3. Recursively build child nodes for each populated backet
        for key, bucket_data in buckets.items():
            node.children[key] = self._build_recursive(bucket_data)

        return node

    def range_search(self, query_ranges):
        """
        Searches the Quadtree for movies within the specified ranges.
        query_ranges: A list of tuples [(min1, max2), (min2, max2), ...]
        """
        results = []
        self._search_recursive(self.root, query_ranges, results)
        return results

    def _search_recursive(self, node, query_ranges, results): 
        if node is None:
            return
        
        #1. check if the pivot movie in this node is within the query range
        movie_vector = [node.movie_data[dim] for dim in self.dimensions]

        is_inside = True
        for i in range(len(query_ranges)):
            q_min, q_max = query_ranges[i]
            if not (q_min <= movie_vector[i] <= q_max):
                is_inside = False
                break

        if is_inside:
            results.append(node.movie_data)

        #2. Determine which child quadrants to explore
        #For each dimension, we check if the search range is below the pivot (0),
        #above the pivot(1), or spans across the pivot (both 0 and 1).

        possible_bits =[]
        for i in range(len(self.dimensions)):
            q_min, q_max = query_ranges[i]
            pivot_val = movie_vector[i]

            bits = []
            if q_min < pivot_val:
                bits.append("0")
            if q_max >= pivot_val:
                bits.append("1")
            possible_bits.append(bits)

        #3.Generate all valid quad_keys that overlap with the query range
        #We use recursion or a simple product to find all combinations of bits
        import itertools
        valid_keys = ["".join(p) for p in itertools.product(*possible_bits)]

        #4. Visit only the children that could contain matching movies
        for key in valid_keys:
            if key in node.children:
                self._search_recursive(node.children[key], query_ranges, results)