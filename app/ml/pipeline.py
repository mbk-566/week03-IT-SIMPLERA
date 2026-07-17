import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Union, List
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestRegressor

class SteelDataEncoder(BaseEstimator, TransformerMixin):
    """
    A custom Scikit-learn transformer that takes raw steel industry energy data
    (with categorical variables and numeric values) and converts it into a
    one-hot encoded array. This ensures all encoding logic is stored inside the
    final joblib pipeline, preventing data leakage and preprocessing bugs.
    """
    def __init__(self, is_production: bool = True):
        self.is_production = is_production
        
        if self.is_production:
            # Production pipeline excludes target leakage feature CO2(tCO2)
            self.numeric_features = [
                'Lagging_Current_Reactive.Power_kVarh',
                'Leading_Current_Reactive_Power_kVarh',
                'Lagging_Current_Power_Factor',
                'Leading_Current_Power_Factor',
                'NSM'
            ]
        else:
            # Academic pipeline includes CO2(tCO2) to match Week 2 exact structure
            self.numeric_features = [
                'Lagging_Current_Reactive.Power_kVarh',
                'Leading_Current_Reactive_Power_kVarh',
                'CO2(tCO2)',
                'Lagging_Current_Power_Factor',
                'Leading_Current_Power_Factor',
                'NSM'
            ]
            
        self.categorical_features = {
            'Load_Type': ['Light_Load', 'Medium_Load', 'Maximum_Load'],
            'Day_of_week': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            'WeekStatus': ['Weekday', 'Weekend']
        }
        
        # Define the exact columns order for modeling
        self.feature_columns_ = []
        self.feature_columns_.extend(self.numeric_features)
        for cat_col, categories in self.categorical_features.items():
            for category in categories:
                self.feature_columns_.append(f"{cat_col}_{category}")
                
    def fit(self, X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]], y=None):
        return self
        
    def transform(self, X: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]]) -> np.ndarray:
        if isinstance(X, dict):
            X = pd.DataFrame([X])
        elif isinstance(X, list):
            X = pd.DataFrame(X)
        elif not isinstance(X, pd.DataFrame):
            raise ValueError("Input data must be a pandas DataFrame, a dict, or a list of dicts.")
            
        X = X.copy()
        
        # Standardize capitalization of columns in input if needed
        # (e.g. if front-end or API inputs vary in case slightly)
        column_map = {c.lower(): c for c in X.columns}
        
        rows = []
        for _, row in X.iterrows():
            encoded_row = {}
            
            # 1. Map numeric features
            for num_col in self.numeric_features:
                val = self._get_value_by_case_insensitive_key(row, num_col, column_map)
                encoded_row[num_col] = float(val) if val is not None else 0.0
                
            # 2. Map categorical features
            for cat_col, categories in self.categorical_features.items():
                raw_val = self._get_value_by_case_insensitive_key(row, cat_col, column_map)
                for val in categories:
                    col_name = f"{cat_col}_{val}"
                    if raw_val is not None and str(raw_val).strip().lower() == val.lower():
                        encoded_row[col_name] = 1
                    else:
                        encoded_row[col_name] = 0
                        
            rows.append(encoded_row)
            
        transformed_df = pd.DataFrame(rows, columns=self.feature_columns_)
        return transformed_df.values

    def _get_value_by_case_insensitive_key(self, row: pd.Series, key: str, column_map: Dict[str, str]) -> Any:
        # Check standard key
        if key in row:
            return row[key]
        # Check lower key
        lower_key = key.lower()
        if lower_key in column_map:
            actual_key = column_map[lower_key]
            return row[actual_key]
        return None

def build_energy_pipeline(is_production: bool = True, n_pca_components: int = 10, rf_params: Dict[str, Any] = None) -> Pipeline:
    """
    Creates a unified training pipeline.
    Pipeline flow: Data Encoding -> StandardScaler scaling -> PCA dimensionality reduction -> RandomForest model
    """
    if rf_params is None:
        rf_params = {
            'n_estimators': 100,
            'max_depth': 15,
            'random_state': 42,
            'n_jobs': -1
        }
        
    steps = [
        ('encoder', SteelDataEncoder(is_production=is_production)),
        ('scaler', StandardScaler()),
        ('pca', PCA(n_components=n_pca_components, random_state=42)),
        ('model', RandomForestRegressor(**rf_params))
    ]
    
    return Pipeline(steps)

def save_pipeline(pipeline: Pipeline, file_path: str) -> None:
    """Saves a Scikit-Learn pipeline to a joblib file."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    joblib.dump(pipeline, file_path)
    print(f"Pipeline saved successfully to: {file_path}")

def load_pipeline(file_path: str) -> Pipeline:
    """Loads a Scikit-Learn pipeline from a joblib file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Model file not found at: {file_path}")
    return joblib.load(file_path)
