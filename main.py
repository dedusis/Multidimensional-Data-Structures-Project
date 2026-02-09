import pandas as pd
import time
import sys

from range_tree import RangeTree
from lsh import MyLSH
from r_tree import RTree
from kd_tree import KDTree
from quad_tree import QuadTree

def menu():
    print("\n" + "="*40)
    print("ΣΥΣΤΗΜΑ ΑΝΑΖΗΤΗΣΗΣ ΤΑΙΝΙΩΝ")
    print("="*40)
    print("1. Φόρτωση Δεδομένων & Χτίσιμο Δέντρων")
    print("2. Αναζήτηση με RANGE TREE + LSH")
    print("3. Αναζήτηση με R-TREE + LSH")
    print("4. Αναζήτηση με KD-TREE + LSH")
    print("5. Αναζήτηση με QUADTREE + LSH")
    print("6. Έξοδος")
    print("-" * 40)
    return input("Επιλογή: ")

def main():
    movies_list = []
    df_full = None
    range_idx = None
    rtree_idx = None
    lsh_idx = None
    kd_idx = None
    quad_idx = None

    while True:
        choice = menu()

        if choice == '1':
            print("\n[1/4] Διαβάζω το Excel...")
            cols = ['id', 'title', 'release_date', 'popularity', 'vote_average', 'runtime', 'genre_names']
            df_full = pd.read_excel("data_movies_clean.xlsx", usecols=cols)

            df_full['year'] = pd.to_datetime(df_full['release_date'], errors='coerce').dt.year
            df_full = df_full.dropna(subset=['year', 'popularity', 'vote_average', 'runtime', 'genre_names'])

            if len(df_full) > 30000:
                df_sample = df_full.sample(n=30000, random_state=42)
            else:
                df_sample = df_full

            movies_list = df_sample.to_dict('records')
            print(f"-> Φορτώθηκαν {len(movies_list)} ταινίες (Τυχαίο δείγμα).")

            print("[2/6] Κατασκευή R-Tree (4 διαστάσεις)...")
            start = time.time()
            rtree_idx = RTree()
            rtree_idx.build(movies_list)
            print(f"    Χρόνος R-Tree: {time.time() - start:.4f} δευτ.")


            print("[3/6] Κατασκευή Range Tree (4 διαστάσεις)...")
            start = time.time()
            range_idx = RangeTree(movies_list)
            print(f"    Χρόνος Range Tree: {time.time() - start:.4f} δευτ.")


            print("[4/6] Κατασκευή KD-Tree...")
            start = time.time()
            kd_idx = KDTree()
            kd_idx.build(movies_list)
            print(f"    Χρόνος KD-Tree: {time.time() - start:.4f} δευτ.")


            print("[5/6] Κατασκευή QuadTree...")
            start = time.time()
            quad_idx = QuadTree()
            quad_idx.build(movies_list)
            print(f"    Χρόνος QuadTree: {time.time() - start:.4f} δευτ.")

            print("[6/6] Κατασκευή LSH Index...")
            lsh_idx = MyLSH(n_hashes=40, n_bands=10)
            for m in movies_list:
                lsh_idx.add_movie(m['id'], m['genre_names'])

            print(">> ΟΛΕΣ ΟΙ ΔΟΜΕΣ ΕΤΟΙΜΕΣ!")

        elif choice in ['2', '3', '4', '5']:
            if not movies_list:
                print("Σφάλμα: Πρέπει πρώτα να επιλέξεις το (1)!")
                continue

            try:
                y1 = int(input("Έτος από: "))
                y2 = int(input("Έτος έως: "))
                p1 = float(input("Popularity από: "))
                p2 = float(input("Popularity έως: "))
                v1 = float(input("Rating από: "))
                v2 = float(input("Rating έως: "))
                r1 = float(input("Runtime από: "))
                r2 = float(input("Runtime έως: "))
                limits = [(y1, y2), (p1, p2), (v1, v2), (r1, r2)]

                start_time = time.time()

                if choice == '2':
                    limits = [(y1, y2), (p1, p2), (v1, v2), (r1, r2)]
                    results_raw = range_idx.query(range_idx.root, limits)
                    unique_results = {m['id']: m for m in results_raw}
                    found_movies = list(unique_results.values())

                elif choice == '3':
                    oria = (float(y1), float(p1), float(v1), float(r1),
                            float(y2), float(p2), float(v2), float(r2))
                    results_raw = rtree_idx.search(oria)
                    found_ids = [m.object for m in results_raw]
                    found_movies = [m for m in movies_list if m['id'] in found_ids]

                elif choice == '4':
                    found_movies = kd_idx.search(limits)

                elif choice == '5':
                    found_movies = quad_idx.search(limits)

                duration = time.time() - start_time

                df_temp = pd.DataFrame(movies_list)
                true_count = len(df_temp[
                    (df_temp['year'] >= y1) & (df_temp['year'] <= y2) &
                    (df_temp['popularity'] >= p1) & (df_temp['popularity'] <= p2) &
                    (df_temp['vote_average'] >= v1) & (df_temp['vote_average'] <= v2) &
                    (df_temp['runtime'] >= r1) & (df_temp['runtime'] <= r2)
                ])

                print(f"\nΑΠΟΤΕΛΕΣΜΑΤΑ:")
                print(f"- Δέντρο βρήκε: {len(found_movies)} ταινίες")
                print(f"- Pandas βρήκε: {true_count} ταινίες")
                print(f"- Χρόνος: {duration:.4f} δευτ.")

                if found_movies:
                    # Σταθερή επιλογή target για ΟΛΑ τα δέντρα:
                    found_movies.sort(key=lambda m: m['id'])
                    target = found_movies[0]

                    print(f"Επιλεγμένη ταινία: {target['title']} | Είδη: {target.get('genre_names', [])}")

                    if not target.get('genre_names'):
                        print("Η επιλεγμένη ταινία δεν έχει είδη, δεν τρέχει LSH.")
                    else:
                        similar_ids = lsh_idx.find_similar(target['genre_names'])

                        print(f"Προτάσεις LSH για είδη {target['genre_names']}:")
                        count = 0
                        for mid in similar_ids:
                            if mid == target['id']:
                                continue
                            m_data = next((x for x in movies_list if x['id'] == mid), None)
                            if m_data:
                                print(f" - {m_data['title']} | {m_data.get('genre_names', [])}")
                                count += 1
                            if count >= 5:
                                break
                else:
                    print("Δεν βρέθηκαν αποτελέσματα.")

            except ValueError:
                print("Λάθος στην εισαγωγή δεδομένων (βάλτε αριθμούς).")

        elif choice == '6':
            print("Έξοδος...")
            break

if __name__ == "__main__":
    main()
