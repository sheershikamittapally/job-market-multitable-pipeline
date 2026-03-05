import pandas as pd

def load_csv(path: str, nrows=None, usecols=None) -> pd.DataFrame:
    """
    Load a CSV file the given path and return a pandas DataFrame.
    """
    return pd.read_csv(path, nrows=nrows, usecols=usecols)