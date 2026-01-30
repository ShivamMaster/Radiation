import pandas as pd

def check_tnbc():
    try:
        # Load the excel file
        df = pd.read_excel('Clinical_and_Other_Features.xlsx', header=1) # Header is usually on the second row (index 1) or first, need to check. 
        # Often TCIA excel files have a few description rows. Let's try header 1 first or 0.
        # Actually, let's just inspect it or try to load.
        # If it fails, we'll try another header row.
        
        # Print columns to find the right names
        print("Columns:", df.columns.tolist())
        
        # Identify Likely Columns (case insensitive search if needed, but let's assume standard names or finding them)
        # Based on typical TCIA files, they might have specific names.
        
        # Filter for TNBC
        # Values are 0 (neg), 1 (pos). Convert to numeric to handle likely string headers/legends.
        
        # Use straight column names based on previous inspection
        # Coerce to numeric (invalid parsing will be NaN)
        df['ER_val'] = pd.to_numeric(df['ER'], errors='coerce')
        df['PR_val'] = pd.to_numeric(df['PR'], errors='coerce')
        df['HER2_val'] = pd.to_numeric(df['HER2'], errors='coerce')
        
        tnbc_df = df[
            (df['ER_val'] == 0) & 
            (df['PR_val'] == 0) & 
            (df['HER2_val'] == 0)
        ]
        
        print(f"Total Patients (Rows): {len(df)}")
        print(f"TNBC Patients Found: {len(tnbc_df)}")
        
        if len(tnbc_df) > 0:
            print("Sample TNBC Patient IDs:", tnbc_df['Patient ID'].head().tolist())
        
        print(f"Total Patients: {len(df)}")
        print(f"TNBC Patients: {len(tnbc_df)}")
        
        if len(tnbc_df) > 0:
            print("Sample TNBC Patient IDs:", tnbc_df.iloc[:5, 0].tolist())
            
    except Exception as e:
        print(f"Error: {e}")
        # Try reading with header=0 if header=1 failed or columns looked wrong
        try:
             df = pd.read_excel('Clinical_and_Other_Features.xlsx')
             print("Retry with header=0. Columns:", df.columns.tolist())
        except:
            pass

if __name__ == "__main__":
    check_tnbc()
