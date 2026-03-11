"""Unit tests for data validator."""

import pytest
import pandas as pd
import numpy as np
from src.validator import DataValidator, ValidationError
import tempfile
import os


@pytest.fixture
def sample_csv():
    """Create a sample CSV file for testing."""
    data = {
        'id': [1, 2, 3, 4, 5],
        'name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
        'age': [25, 30, None, 35, 40],
        'salary': [50000, 60000, 70000, 80000, 90000]
    }
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        df.to_csv(f.name, index=False)
        yield f.name
    
    os.unlink(f.name)


def test_validator_load_csv(sample_csv):
    """Test loading CSV file."""
    validator = DataValidator(sample_csv)
    assert validator.df is not None
    assert len(validator.df) == 5
    assert list(validator.df.columns) == ['id', 'name', 'age', 'salary']


def test_check_missing_values(sample_csv):
    """Test missing values detection."""
    validator = DataValidator(sample_csv)
    missing = validator.check_missing_values()
    
    assert missing['age'] == 1
    assert missing['id'] == 0
    assert missing['name'] == 0


def test_check_duplicates(sample_csv):
    """Test duplicate detection."""
    validator = DataValidator(sample_csv)
    duplicates = validator.check_duplicates()
    
    assert duplicates == 0


def test_detect_outliers(sample_csv):
    """Test outlier detection."""
    validator = DataValidator(sample_csv)
    outliers = validator.detect_outliers(method='zscore', threshold=2)
    
    # Should not have obvious outliers in this dataset
    assert len(outliers) == 0 or all(len(v) == 0 for v in outliers.values())


def test_validate_complete(sample_csv):
    """Test complete validation."""
    validator = DataValidator(sample_csv)
    result = validator.validate()
    
    assert result.total_rows == 5
    assert len(result.warnings) > 0  # Should detect missing values


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
