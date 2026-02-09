from rtree import index

class RTree:
    def __init__(self):
        p = index.Property()
        p.dimension = 4
        self.idx = index.Index(properties=p)

    def build(self, movies_list):
        for row in movies_list:
            y = float(row.get('year', 0))
            p = float(row.get('popularity', 0))
            v = float(row.get('vote_average', 0))
            r = float(row.get('runtime', 0))
            
            vals = (y, p, v, r, y, p, v, r)
            self.idx.insert(int(row['id']), vals, obj=row['id'])

    def search(self, limits):
        return list(self.idx.intersection(limits, objects=True))