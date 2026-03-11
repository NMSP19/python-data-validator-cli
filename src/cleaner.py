"""Data cleaning utilities."""

import pandas as pd
import numpy as np
from typing import Dict, Optional, List


class DataCleaner:
    """Handles data cleaning and transformation operations."""
    
    def __init__(self, df: pd.DataFrame):
        """Initialize cleaner with dataframe."""
        self.df = df.copy()
        self.changes_log: List[str] = []
    
    def remove_duplicates(self, subset: Optional[List[str]] = None, keep: str = 'first') -> pd.DataFrame:
        """Remove duplicate rows."""
        before = len(self.df)
        self.df = self.df.drop_duplicates(subset=subset, keep=keep)
        removed = before - len(self.df)
        
        self.changes_log.append(f"Removed {removed} duplicate rows")
        return self.df
    
    def fill_missing_values(self, strategy: str = 'mean', columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Handle missing values."""
        if columns is None:
            columns = self.df.columns.tolist()
        
        if strategy == 'mean':
            self.df[columns] = self.df[columns].fillna(self.df[columns].mean())
            self.changes_log.append(f"Filled missing values with mean for {len(columns)} columns")
        
        elif strategy == 'median':
            self.df[columns] = self.df[columns].fillna(self.df[columns].median())
            self.changes_log.append(f"Filled missing values with median for {len(columns)} columns")
        
        elif strategy == 'forward_fill':
            self.df[columns] = self.df[columns].fillna(method='ffill')
            self.changes_log.append(f"Forward filled missing values for {len(columns)} columns")
        
        elif strategy == 'drop':
            before = len(self.df)
            self.df = self.df.dropna(subset=columns)
            removed = before - len(self.df)
            self.changes_log.append(f"Dropped {removed} rows with missing values")
        
        return self.df
    
    def remove_outliers(self, columns: Optional[List[str]] = None, method: str = 'zscore', 
                       threshold: float = 3) -> pd.DataFrame:
        """Remove outliers from numeric columns."""
        if columns is None:
            columns = self.df.select_dtypes(include=[np.number]).columns.tolist()
        
        before = len(self.df)
        
        for col in columns:
            if col not in self.df.columns:
                continue
            
            if method == 'zscore':
                z_scores = np.abs((self.df[col] - self.df[col].mean()) / self.df[col].std())
                self.df = self.df[z_scores < threshold]
            
            elif method == 'iqr':
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - threshold * IQR
                upper = Q3 + threshold * IQR
                self.df = self.df[(self.df[col] >= lower) & (self.df[col] <= upper)]
        
        removed = before - len(self.df)
        self.changes_log.append(f"Removed {removed} outliers using {method}")
        
        return self.df
    
    def normalize_numeric(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Normalize numeric columns to 0-1 range."""
        if columns is None:
            columns = self.df.select_dtypes(include=[np.number]).columns.tolist()
        
        for col in columns:
            min_val = self.df[col].min()
            max_val = self.df[col].max()
            self.df[col] = (self.df[col] - min_val) / (max_val - min_val)
        
        self.changes_log.append(f"Normalized {len(columns)} numeric columns")
        return self.df
    
    def standardize_numeric(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Standardize numeric columns (z-score normalization)."""
        if columns is None:
            columns = self.df.select_dtypes(include=[np.number]).columns.tolist()
        
        for col in columns:
            mean = self.df[col].mean()
            std = self.df[col].std()
            self.df[col] = (self.df[col] - mean) / std
        
        self.changes_log.append(f"Standardized {len(columns)} numeric columns")
        return self.df
    
    def remove_low_variance(self, threshold: float = 0.01) -> pd.DataFrame:
        """Remove columns with low variance."""
        before = len(self.df.columns)
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        variances = self.df[numeric_cols].var()
        
        high_variance_cols = variances[variances > threshold].index.tolist()
        self.df = self.df[high_variance_cols]
        
        removed = before - len(self.df.columns)
        if removed > 0:
            self.changes_log.append(f"Removed {removed} columns with low variance")
        
        return self.df
    
    def get_changes_summary(self) -> str:
        """Get summary of all changes made."""
        return "\n".join(self.changes_log)
