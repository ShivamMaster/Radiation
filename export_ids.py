import pandas as pd
import logging

try:
    # Load clinical data
    df = pd.read_excel('Clinical_and_Other_Features.xlsx', header=1)
    
    # Clean numeric columns
    df['ER_val'] = pd.to_numeric(df['ER'], errors='coerce')
    df['PR_val'] = pd.to_numeric(df['PR'], errors='coerce')
    df['HER2_val'] = pd.to_numeric(df['HER2'], errors='coerce')
    
    # Filter for TNBC (Triple Negative)
    tnbc_df = df[
        (df['ER_val'] == 0) & 
        (df['PR_val'] == 0) & 
        (df['HER2_val'] == 0)
    ]
    
    # Get IDs
    ids = tnbc_df['Patient ID'].unique()
    
    print(f"Found {len(ids)} TNBC Patients.")
    
    # Write to file
    with open('tnbc_patient_ids.txt', 'w') as f:
        for pid in ids:
            f.write(f"{pid}\n")
            
    print("Successfully wrote IDs to tnbc_patient_ids.txt")

except Exception as e:
    print(f"Error: {e}")
