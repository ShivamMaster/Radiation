# Radiomics for TNBC Recurrence Prediction

## Project Overview
This project implements a Radiomics Machine Learning pipeline to predict locoregional recurrence in Triple-Negative Breast Cancer (TNBC) patients using the Duke-Breast-Cancer-MRI dataset.

## Current Status: Mock Mode
Due to environment limitations, this project is currently running in **Mock Mode**:
- **Data Loading**: REAL (164 TNBC patients identified).
- **Feature Extraction**: MOCK (Synthetic random numbers).
- **Model**: REAL logic (Random Forest), but training on noise (AUC ~0.5).

## How to Run
To run the full pipeline (Data Load -> Mock Extract -> Train -> Report):

```bash
python3 src/model_training.py
```

This will:
1. Load clinical data and filter for TNBC.
2. Generate synthetic radiomic features.
3. Train a Random Forest classifier.
4. Output the AUC score and save `feature_importance.png`.

## Next Steps: Moving to Real Science

To convert this from a demo to a real scientific tool, follow these steps:

### 1. Fix the Environment
You need a Python environment that supports `pyradiomics` (requires C++ build tools) and `xgboost` (requires OpenMP).

**Recommended**: Use Anaconda.
```bash
conda create -n radonc python=3.9
conda activate radonc
conda install -c conda-forge pyradiomics xgboost simpleitk pandas scikit-learn seaborn
```

### 2. Download the Images
Currently, we only have metadata. You need the actual MRI scans.
1. Go to [Duke-Breast-Cancer-MRI on TCIA](https://wiki.cancerimagingarchive.net/pages/viewpage.action?pageId=70226903).
2. Download the images (you can use the NBIA Data Retriever).
3. Update `src/model_training.py` or `src/feature_extractor.py` to point to the folder where you saved the images.

### 3. Switch to Real Features
Once `pyradiomics` is installed and images are downloaded:
1. Open `src/feature_extractor.py`.
2. Delete the `MockRadiomicsFeatureExtractor` class.
3. Uncomment the import `from radiomics import featureextractor`.
4. Ensure `image_path` passed to `extract_features` is a valid file path to a NIfTI/DICOM file.
