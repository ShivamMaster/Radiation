import pandas as pd
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_clinical_data(filepath):
    """
    Load clinical data and filter for TNBC patients.
    TNBC = ER Negative, PR Negative, HER2 Negative.
    """
    if not os.path.exists(filepath):
        logging.error(f"Clinical file not found at {filepath}")
        return None

    try:
        # Load with header=1 (Second row) based on log analysis
        df = pd.read_excel(filepath, header=1)
        
        # Debug: Log columns
        logging.info(f"Clinical Data Columns: {df.columns.tolist()}")
        
        # Normalize column names to handle potential issues (though we checked them earlier)
        # Based on verification, the columns were ER, PR, HER2
        
        # Verify columns exist
        required_cols = ['ER', 'PR', 'HER2']
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
             # Try to find them if they have spaces or different case
             logging.warning(f"Missing text columns: {missing}. Searching...")
             for req in missing:
                 matches = [c for c in df.columns if req in c]
                 if matches:
                     logging.info(f"Found match for {req}: {matches[0]}")
                     df.rename(columns={matches[0]: req}, inplace=True)
                 else:
                     logging.error(f"Could not find column for {req}")
                     return None
        
        
        # Convert to numeric, forcing errors to NaN
        df['ER_val'] = pd.to_numeric(df['ER'], errors='coerce')
        df['PR_val'] = pd.to_numeric(df['PR'], errors='coerce')
        df['HER2_val'] = pd.to_numeric(df['HER2'], errors='coerce')
        
        # Filter for 0 (Negative)
        tnbc_df = df[
            (df['ER_val'] == 0) & 
            (df['PR_val'] == 0) & 
            (df['HER2_val'] == 0)
        ]
        
        logging.info(f"Loaded clinical data. Total: {len(df)}, TNBC Cohort: {len(tnbc_df)}")
        return tnbc_df
        
    except Exception as e:
        logging.error(f"Error loading clinical data: {e}")
        return None

def load_annotation_boxes(filepath):
    """
    Load annotation boxes for tumor ROI.
    """
    if not os.path.exists(filepath):
        logging.error(f"Annotation file not found at {filepath}")
        return None
        
    try:
        df = pd.read_excel(filepath)
        logging.info(f"Loaded annotation boxes. Total entries: {len(df)}")
        return df
    except Exception as e:
        logging.error(f"Error loading annotation boxes: {e}")
        return None

def get_tnbc_boxes(clinical_df, boxes_df):
    """
    Merge clinical TNBC list with available boxes.
    """
    if clinical_df is None or boxes_df is None:
        return None
        
    # Join on Patient ID
    # boxes_df usually has 'Patient ID' matches clinical
    
    # Check column names in boxes (assumed 'Patient ID')
    # Use standard merge
    
    # Note: Clinical file has 'Patient ID', Boxes file likely has 'Patient ID' too.
    
    merged = pd.merge(clinical_df, boxes_df, on='Patient ID', how='inner')
    
    logging.info(f"TNBC Patients with Annotation Boxes: {len(merged)}")
    return merged

if __name__ == "__main__":
    # Test execution
    base_dir = "."
    clinical_file = os.path.join(base_dir, "Clinical_and_Other_Features.xlsx")
    boxes_file = os.path.join(base_dir, "Annotation_Boxes.xlsx")
    
    clin_df = load_clinical_data(clinical_file)
    box_df = load_annotation_boxes(boxes_file)
    
    if clin_df is not None and box_df is not None:
        tnbc_boxes = get_tnbc_boxes(clin_df, box_df)
        if tnbc_boxes is not None:
            print("First 5 TNBC with Boxes:")
            print(tnbc_boxes[['Patient ID', 'Start Row', 'Start Column', 'End Row', 'End Column']].head())
