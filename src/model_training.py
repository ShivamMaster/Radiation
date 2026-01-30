import pandas as pd
import numpy as np
import logging
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectFromModel
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, roc_curve, accuracy_score
from data_loader import load_clinical_data, load_annotation_boxes, get_tnbc_boxes
from feature_extractor import FeatureExtractor

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def train_model():
    # 1. Load Data
    base_dir = "."
    clinical_file = "Clinical_and_Other_Features.xlsx"
    boxes_file = "Annotation_Boxes.xlsx"
    
    clin_df = load_clinical_data(clinical_file)
    box_df = load_annotation_boxes(boxes_file)
    
    if clin_df is None or box_df is None:
        return
        
    tnbc_cohort = get_tnbc_boxes(clin_df, box_df)
    
    if tnbc_cohort is None or len(tnbc_cohort) == 0:
        logging.error("No TNBC patients found.")
        return

    # 2. Extract Features
    extractor = FeatureExtractor()
    X = []
    y = []
    patient_ids = []
    
    # Target Variable: 'Recurrence event(s)' (0=No, 1=Yes)
    target_col = 'Recurrence event(s)' 
    
    if target_col not in tnbc_cohort.columns:
        # Fallback based on column inspection
        logging.warning(f"Target column '{target_col}' not found. Checking alternatives...")
        possible = [c for c in tnbc_cohort.columns if 'Recurr' in c and 'event' in c]
        if possible:
            target_col = possible[0]
            logging.info(f"Using '{target_col}' as target.")
        else:
            logging.error("Could not find Recurrence target column.")
            return

    logging.info("Starting Feature Extraction (Mock)...")
    
    for idx, row in tnbc_cohort.iterrows():
        pid = row['Patient ID']
        
        # Mocking image path (None)
        features = extractor.extract_features(None, None)
        
        # Convert dictionary to values
        keys = sorted(features.keys())
        vals = [features[k] for k in keys]
        
        X.append(vals)
        y.append(row[target_col])
        patient_ids.append(pid)
        
        if idx == 0:
            feature_names = keys

    # Robust conversion
    X = np.array(X)
    # Convert y to numeric, coercing errors (like the legend string) to NaN
    y = pd.to_numeric(y, errors='coerce')
    y = np.array(y)
    
    # Handle NaNs in target
    valid_mask = ~np.isnan(y)
    X = X[valid_mask]
    y = y[valid_mask]
    
    logging.info(f"Final Dataset: X shape={X.shape}, y shape={y.shape}")
    logging.info(f"Class Balance: Positive={sum(y==1)}, Negative={sum(y==0)}")

    if len(y) < 10:
        logging.error("Not enough data points for training.")
        return

    # 3. Pipeline
    # Normalization
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Feature Selection (LASSO)
    lasso = LogisticRegression(penalty='l1', solver='liblinear', random_state=42, C=0.1)
    selector = SelectFromModel(lasso)
    X_selected = selector.fit_transform(X_scaled, y)
    
    selected_indices = selector.get_support(indices=True)
    selected_features = [feature_names[i] for i in selected_indices]
    
    logging.info(f"Selected {len(selected_features)} features: {selected_features}")
    
    # If no features selected, use all (fallback)
    if X_selected.shape[1] == 0:
        logging.warning("LASSO selected 0 features. Using all features.")
        X_selected = X_scaled
        selected_features = feature_names

    # 4. Random Forest Model
    # Using RF as robust alternative to XGBoost (which had libomp issues)
    rf = RandomForestClassifier(n_estimators=100, random_state=42)
    
    # 5. Cross-Validation
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    auc_scores = cross_val_score(rf, X_selected, y, cv=cv, scoring='roc_auc')
    
    logging.info(f"5-Fold CV AUC: {auc_scores.mean():.4f} (+/- {auc_scores.std():.4f})")
    
    # Train final model
    rf.fit(X_selected, y)
    
    # Plot Feature Importance
    if len(selected_features) > 0:
        importances = rf.feature_importances_
        indices = np.argsort(importances)[::-1]
        
        top_n = min(5, len(selected_features))
        
        plt.figure(figsize=(10, 6))
        plt.title("Top Feature Importances (Radiomics - Random Forest)")
        plt.bar(range(top_n), importances[indices[:top_n]], align="center")
        plt.xticks(range(top_n), [selected_features[i] for i in indices[:top_n]], rotation=45)
        plt.tight_layout()
        plt.savefig('feature_importance.png')
        logging.info("Saved feature_importance.png")

if __name__ == "__main__":
    train_model()
