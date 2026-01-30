import numpy as np
import pandas as pd
import logging

class MockRadiomicsFeatureExtractor:
    """
    Mock Feature Extractor to replace pyradiomics when installation fails.
    Generates synthetic radiomic features.
    """
    def __init__(self, **kwargs):
        logging.warning("Using MockRadiomicsFeatureExtractor due to missing pyradiomics.")
        self.settings = kwargs

    def execute(self, image, mask, **kwargs):
        """
        Simulate feature extraction.
        Returns a dictionary of features.
        """
        features = {}
        
        # simulated feature classes
        classes = ['shape', 'firstorder', 'glcm', 'glrlm', 'glszm']
        
        # simulated feature names (subset of common ones)
        feature_names = {
            'shape': ['Elongation', 'Flatness', 'Sphericity', 'SurfaceArea', 'Volume'],
            'firstorder': ['Energy', 'Entropy', 'Mean', 'Median', 'Skewness'],
            'glcm': ['Contrast', 'Correlation', 'Energy', 'Homogeneity', 'Probability'],
            'glrlm': ['GrayLevelNonUniformity', 'RunLengthNonUniformity'],
            'glszm': ['SizeZoneNonUniformity', 'ZonePercentage']
        }
        
        # Generate random values
        # In a real scenario, these would come from the image/mask.
        for cls in classes:
            names = feature_names.get(cls, ['Feature1', 'Feature2'])
            for name in names:
                # Key format: original_<class>_<feature>
                key = f"original_{cls}_{name}"
                value = np.random.normal(loc=0.5, scale=0.1) # Random float
                features[key] = value
                
        return features

# Wrapper to expose a compatible interface
class FeatureExtractor:
    def __init__(self):
        try:
            from radiomics import featureextractor
            self.extractor = featureextractor.RadiomicsFeatureExtractor()
            # biomarker settings
            self.extractor.enableAllFeatures() 
        except ImportError:
            self.extractor = MockRadiomicsFeatureExtractor()
    
    def extract_features(self, image_path, mask_path):
        # In this pipeline, we might not have images, so we mock the input too.
        # If image_path is None, we just pass None.
        return self.extractor.execute(image_path, mask_path)

if __name__ == "__main__":
    extractor = FeatureExtractor()
    feats = extractor.extract_features(None, None)
    print("Extracted Mock Features:")
    for k, v in list(feats.items())[:5]:
        print(f"{k}: {v}")
