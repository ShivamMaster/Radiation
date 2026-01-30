import pandas as pd

def check_recurrence():
    try:
        df = pd.read_excel('Clinical_and_Other_Features.xlsx', header=1)
        
        cols = [c for c in df.columns if 'Recurr' in str(c)]
        print("Recurrence Columns:", cols)
        
        for c in cols:
            print(f"Unique values in {c}:", df[c].unique()[:10])
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_recurrence()
