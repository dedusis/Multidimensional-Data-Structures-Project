import time
from src.data_loader import load_and_clean_data
from src.kd_tree import KDTree
from src.quad_tree import QuadTree

def get_user_query(dimensions):
    """
    Asks the user for range values for each dimension via the terminal.
    """
    print("\n--- Search Movies (Range Query) ---")
    query_ranges = []

    for dim in dimensions:
        clean_name = dim.replace('_scaled', '')
        try:
            low = float(input(f"  Enter minimum value for {dim} (0.0 to 1.0): "))
            high = float(input(f"  Enter maximum value for {dim} (0.0 to 1.0): "))
            query_ranges.append((low, high))
        except ValueError:
            print("  Invalid input. Using default range (0.0, 1.0).")
            query_ranges.append((0.0, 1.0))

    return query_ranges

def main():
    file_path = 'data/movies_metadata.csv'

    try:
        # 1. Load and clean
        df, scaled_dims = load_and_clean_data(file_path)

        # 2. Build K-D Tree
        start_time = time.time()
        kd_tree = KDTree()
        kd_tree.build(df, scaled_dims)

        print(f"K-D Tree built in: {time.time() - start_time:.4f} seconds")
        
        # 3. Build K-D Tree
        start_time = time.time()
        q_tree = QuadTree()
        q_tree.build(df, scaled_dims)
        print(f"Quadtree built in: {time.time() - start_time:.4f} seconds")

        # 4. Get User Input
        user_query = get_user_query(scaled_dims)
        
        # 5. Execute Search in K-D Tree
        start_time = time.time()
        kd_results = kd_tree.range_search(user_query)
        kd_time = time.time() - start_time

        # 6. Execute Search in K-D Tree
        start_time = time.time()
        q_results = q_tree.range_search(user_query)
        q_time = time.time() - start_time

        # 7. Display Results and comparison
        print("\n" + "="*40)
        print(f"RESULTS COMPARISON")
        print(f"K-D Tree found {len(kd_results)} movies in {kd_time:.6f}s")
        print(f"Quadtree found {len(q_results)} movies in {q_time:.6f}s")
        print("="*40)

        print("\nSample Results (from K-D Tree):")
        for movie in kd_results[:5]:
            print(f"- {movie['title']} | Vote: {movie['vote_average']} | Year: {int(movie['year'])}")

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()