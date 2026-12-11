import pandas as pd

def load_ai4i_dataset(csv_path: str) -> pd.DataFrame:

    df = pd.read_csv(csv_path)

    #Cleaning the column names
    df.columns = (
        df.columns
        .str.lower()
        .str.replace(r"\s*\[.*?\]", "", regex=True)
        .str.strip()
        .str.replace(" ", "_")
    )
    df['product_type']=df.pop("type")

    bool_columns = [
        "machine_failure",
        "twf",
        "hdf",
        "pwf",
        "osf",
        "rnf"
    ]

    for col in bool_columns:
        df[col] = df[col].astype(bool)

    return df