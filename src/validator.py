"""Core validation logic for data files."""

import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import pandas as pd
import numpy as np


@dataclass
class ValidationError:
    """Represents a single validation error."""
    row: int
    column: str
    value: str
    message: str


@dataclass
class ValidationResult:
    """Results from a validation operation."""
    valid_rows: int
    invalid_rows: int
    total_rows: int
    errors: List[ValidationError]
    warnings: List[str]
    
    def is_valid(self) -> bool:
        """Check if validation passed."""
        return self.invalid_rows == 0


class DataValidator:
    """Main validator class for data validation."""
    
    def __init__(self, filepath: str):
        """Initialize validator with data file."""
        self.filepath = filepath
        self.df = None
        self.errors: List[ValidationError] = []
        self.warnings: List[str] = []
        self.load_data()
    
    def load_data(self):
        """Load data from file."""
        if self.filepath.endswith('.csv'):
            self.df = pd.read_csv(self.filepath)
        elif self.filepath.endswith('.json'):
            self.df = pd.read_json(self.filepath)
        else:
            raise ValueError(f"Unsupported file format: {self.filepath}")
    
    def check_missing_values(self) -> Dict[str, int]:
        """Check for missing values in each column."""
        return self.df.isnull().sum().to_dict()
    
    def check_duplicates(self) -> int:
        """Check for duplicate rows."""
        return self.df.duplicated().sum()
    
    def check_data_types(self, schema: Optional[Dict]) -> List[ValidationError]:
        """Validate data types against schema."""
        errors = []
        if not schema:
            return errors
        
        for col, dtype_info in schema.get('columns', {}).items():
            if col not in self.df.columns:
                errors.append(ValidationError(
                    row=-1,
                    column=col,
                    value='',
                    message=f"Column '{col}' not found in data"
                ))
                continue
            
            expected_type = dtype_info.get('type', 'string')
            for idx, value in self.df[col].items():
                if pd.isna(value):
                    if dtype_info.get('required', False):
                        errors.append(ValidationError(
                            row=idx,
                            column=col,
                            value=str(value),
                            message=f"Required column '{col}' has missing value"
                        ))
                    continue
                
                if not self._validate_type(value, expected_type):
                    errors.append(ValidationError(
                        row=idx,
                        column=col,
                        value=str(value),
                        message=f"Expected {expected_type}, got {type(value).__name__}"
                    ))
        
        return errors
    
    def _validate_type(self, value: any, expected_type: str) -> bool:
        """Check if value matches expected type."""
        try:
            if expected_type == 'integer':
                int(value)
            elif expected_type == 'number':
                float(value)
            elif expected_type == 'boolean':
                if value not in [True, False, 'true', 'false', '1', '0']:
                    return False
            return True
        except (ValueError, TypeError):
            return False
    
    def detect_outliers(self, method: str = 'zscore', threshold: float = 3) -> Dict[str, List[int]]:
        """Detect outliers in numeric columns."""
        outliers = {}
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            col_outliers = []
            if method == 'zscore':
                z_scores = np.abs((self.df[col] - self.df[col].mean()) / self.df[col].std())
                col_outliers = self.df[z_scores > threshold].index.tolist()
            elif method == 'iqr':
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - threshold * IQR
                upper = Q3 + threshold * IQR
                col_outliers = self.df[(self.df[col] < lower) | (self.df[col] > upper)].index.tolist()
            
            if col_outliers:
                outliers[col] = col_outliers
        
        return outliers
    
    def validate(self, schema: Optional[Dict] = None) -> ValidationResult:
        """Run complete validation."""
        self.errors = []
        self.warnings = []
        
        # Check data types
        if schema:
            self.errors.extend(self.check_data_types(schema))
        
        # Check missing values
        missing = self.check_missing_values()
        if missing:
            for col, count in missing.items():
                if count > 0:
                    self.warnings.append(f"Column '{col}' has {count} missing values")
        
        # Check duplicates
        duplicates = self.check_duplicates()
        if duplicates > 0:
            self.warnings.append(f"Found {duplicates} duplicate rows")
        
        # Detect outliers
        outliers = self.detect_outliers()
        for col, indices in outliers.items():
            self.warnings.append(f"Column '{col}' has {len(indices)} potential outliers")
        
        valid_rows = len(self.df) - len(set(e.row for e in self.errors if e.row >= 0))
        
        return ValidationResult(
            valid_rows=valid_rows,
            invalid_rows=len(self.errors),
            total_rows=len(self.df),
            errors=self.errors,
            warnings=self.warnings
        )
