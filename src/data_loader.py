import pandas as pd 
import numpy as np 
from sklearn.preprocessing import MinMaxScaler

def load_and_clean_data(file_path):
    print("Loading data...")
    #load only necessary columns to same memory
    cols_to_use = ['id', 'title', 'budget', 'popularity', 'release_date', 'runtime', 'vote_average', 'genres']
    df = pd.read_csv(file_path, usecols=cols_to_use, low_memory=False)
    #1. Convert release_date to year (numerical)
    df['year'] = pd.to_datetime(df['release_date'], errors='coerce').dt.year

    #2. Convert budget and popularity to numbers (handling potential strings)
    df['budget'] = pd.to_numeric(df['budget'], errors='coerce')
    df['popularity'] = pd.to_numeric(df['popularity'], errors='coerce')

    #3. Define the 5 dimensions for indexing and remove rows woth missing values
    dimensions = ['budget', 'popularity', 'runtime', 'vote_average', 'year']
    df = df.dropna(subset=dimensions)

    #4. Filtering: keep only logical values (e.g. budget > 0)
    df = df[df['budget'] > 0]

    print(f"Cleanup complete. {len(df)} movies ready for processing.")

    #5. Normalization (Scaling) to range [0, 1]
    #This is crucial for k-d trees so that all dimensions have equal weight
    scaler = MinMaxScaler()
    scaled_dims = [d + '_scaled' for d in dimensions]
    df[scaled_dims] = scaler.fit_transform(df[dimensions])

    return df, scaled_dims

if __name__ == "__main__":
    #test run logic
    try:
        data, dims = load_and_clean_data('data/movies_metadata.csv')
        print("Dimensions used for indexing:", dims)
        print("Sample of normalised data:")
        print(data[dims].head())
    except Exception as e:
        print(f"An error occurred: {e}") 