import numpy as np

class KDNode:
    def __init__(self, movie_data, axis, left=None, right=None):
        self.movie_data = movie_data #all info for the movie (id, title, vector)
        self.axis = axis             #the dimension used to split al this level
        self.left = left             #left child
        self.right = right           #right child

class KDTree:
    def __init__(self):
        self.root = None
        self.dimensions = None
        
    def build(self, df, dimensions): 
        """
        Build the k-d tree from the cleaned DataFrame.
        df: The normalized DataFrame from data_loader
        dimensions: List of column names (e.g., ['budget', popularity', ktl...])
        """
        self.dimensions = dimensions
        #convert DataFrame to a list of records for easier recursive processing
        data_list = df.to_dict('records')
        self.root = self._build_recursive(data_list, depth=0)
        print("k-d Tree built successfully.")

    def _build_recursive(self, data_list, depth):
        if not data_list:
            return None

        #1. choose the axis based on the current depth
        #k is the number of dimensions
        k = len(self.dimensions)
        axis = depth % k 
        axis_name = self.dimensions[axis]

        #2. Sort the data by the chosen axis and find the median
        #Sorting helps keep the tree balanced
        data_list.sort(key=lambda x: x[axis_name])
        median_idx = len(data_list) // 2

        #3. create the node and recurse
        return KDNode(
            movie_data = data_list[median_idx],
            axis = axis,
            left = self._build_recursive(data_list[:median_idx], depth + 1),
            right = self._build_recursive(data_list[median_idx + 1:], depth + 1)
        )

    def range_search(self, query_ranges): 
        """
        Searches the tree for movies within the spesified ranges.
        query_ranges: A list of tuples [(min1, max1), (min2, max2), ...] for each dimension.
        """
        results = []
        self._search_recursive(self.root, query_ranges, results)
        return results

    def _search_recursive(self, node, query_ranges, results):
        if node is None:
            return
        
        #1. Get the movie's vector ( the 5 normalised values)
        #we assume movie_data is a dict from the DataFrame
        movie_vector = [node.movie_data[dim] for dim in self.dimensions]

        #2. Check if the current movie is wothin the search ranges
        is_inside = True
        for i in range(len(query_ranges)):
            q_min, q_max = query_ranges[i]
            if not (q_min <= movie_vector[i] <= q_max):
                is_inside = False
                break

        if is_inside:
            results.append(node.movie_data)

        #3. Decide which subtrees to visit
        axis = node.axis
        q_min, q_max = query_ranges[axis]

        node_value = movie_vector[axis]

        #if the search range overlaps with the left side, go left
        if q_min <= node_value:
            self._search_recursive(node.left, query_ranges, results)

        #if the search range overlaps with the right side, go right
        if q_max >= node_value:
            self._search_recursive(node.right, query_ranges, results)