# Python Data Validator CLI

## Overview
A powerful command-line tool for validating, cleaning, and transforming CSV/JSON data files. Built with Python, Click, and pandas, this tool helps data engineers and analysts catch data quality issues before processing.

**Key Features**: Schema validation, data type checking, missing value detection, outlier identification, and automatic data transformation.

## Tech Stack
- **Language**: Python 3.9+
- **CLI Framework**: Click
- **Data Processing**: pandas, NumPy
- **Validation**: Great Expectations (optional)
- **Testing**: pytest
- **Logging**: Python logging

## Features
- ✅ CSV and JSON file validation
- ✅ Schema definition and enforcement (JSON schema)
- ✅ Data type validation and coercion
- ✅ Missing value detection and handling
- ✅ Outlier detection (IQR, Z-score methods)
- ✅ Duplicate row detection
- ✅ Data profiling and statistics
- ✅ Automatic data transformation
- ✅ Detailed error reporting with line numbers
- ✅ Batch processing of multiple files
- ✅ Export validation results to JSON/CSV
- ✅ Configurable validation rules

## Installation

```bash
# Clone repository
git clone https://github.com/NMSP19/python-data-validator-cli.git
cd python-data-validator-cli

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

## Quick Start

### Basic Validation
```bash
# Validate a CSV file
python -m validator validate data.csv

# Validate JSON file
python -m validator validate data.json

# Validate with schema
python -m validator validate data.csv --schema schema.json
```

### Data Profiling
```bash
# Get data statistics
python -m validator profile data.csv

# Export profile to JSON
python -m validator profile data.csv --output profile.json
```

### Data Cleaning
```bash
# Remove duplicates
python -m validator clean data.csv --remove-duplicates

# Handle missing values
python -m validator clean data.csv --fill-missing mean

# Remove outliers
python -m validator clean data.csv --remove-outliers zscore:3

# Save cleaned data
python -m validator clean data.csv --output cleaned_data.csv
```

### Batch Processing
```bash
# Validate multiple files
python -m validator batch validate *.csv

# Clean all CSV files in directory
python -m validator batch clean data/ --output cleaned/
```

## Project Structure
```
python-data-validator-cli/
├── src/
│   ├── validator/
│   │   ├── __init__.py
│   │   ├── cli.py              # Click CLI commands
│   │   ├── validator.py        # Validation logic
│   │   ├── cleaner.py          # Data cleaning functions
│   │   ├── profiler.py         # Data profiling
│   │   ├── schema.py           # Schema validation
│   │   └── exceptions.py       # Custom exceptions
│   └── __main__.py
├── tests/
│   ├── test_validator.py
│   ├── test_cleaner.py
│   ├── test_schema.py
│   └── fixtures/
│       ├── valid_data.csv
│       ├── invalid_data.csv
│       └── schema.json
├── examples/
│   ├── sample_data.csv
│   └── sample_schema.json
├── requirements.txt
├── setup.py
└── README.md
```

## Usage Examples

### Example 1: Validate CSV with Schema
```bash
python -m validator validate users.csv --schema users_schema.json
```

**users_schema.json**:
```json
{
  "columns": {
    "id": {"type": "integer", "required": true},
    "email": {"type": "string", "pattern": "^[^@]+@[^@]+\\.[^@]+$"},
    "age": {"type": "integer", "min": 0, "max": 150},
    "salary": {"type": "number", "min": 0}
  }
}
```

### Example 2: Profile Large Dataset
```bash
python -m validator profile sales_data.csv --output report.json
```

**Output includes**:
- Column data types
- Missing value counts
- Duplicate row count
- Statistical summary (mean, median, std, min, max)
- Value distribution
- Outlier detection results

### Example 3: Clean and Transform Data
```bash
python -m validator clean sales.csv \
  --remove-duplicates \
  --fill-missing mean \
  --remove-outliers zscore:3 \
  --output cleaned_sales.csv
```

## Configuration

Create a `validator.config.yaml` file:
```yaml
validation:
  strict_mode: true
  stop_on_error: false
  
cleaning:
  missing_value_strategy: "mean"  # mean, median, drop, forward_fill
  outlier_method: "zscore"        # zscore, iqr
  outlier_threshold: 3
  
output:
  format: "csv"                   # csv, json, parquet
  encoding: "utf-8"
```

## API Usage

```python
from validator.validator import DataValidator
from validator.schema import Schema

# Load and validate
validator = DataValidator('data.csv')
schema = Schema.from_json('schema.json')

results = validator.validate(schema)
print(f"Valid rows: {results.valid_rows}")
print(f"Invalid rows: {results.invalid_rows}")

# Get errors
for error in results.errors:
    print(f"Row {error.row}: {error.message}")
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test
pytest tests/test_validator.py::test_validate_csv
```

## Performance

- **Processes 1M rows** in ~5 seconds
- **Memory efficient** with chunked processing
- **Parallel processing** for large files (optional)

## Error Handling

All validation errors include:
- Row number where error occurred
- Column name
- Expected vs actual value
- Error message

Example:
```
Row 42, Column 'age': Expected integer, got 'twenty-five'
Row 105, Column 'email': Invalid email format
```

## Advanced Features

### Custom Validators
```python
from validator.validator import DataValidator

def age_validator(value):
    if value < 18:
        return False, "Age must be 18+"
    return True, ""

validator = DataValidator('data.csv')
validator.add_custom_validator('age', age_validator)
```

### Outlier Detection
```bash
# Z-score method (default)
python -m validator clean data.csv --remove-outliers zscore:3

# IQR method
python -m validator clean data.csv --remove-outliers iqr:1.5
```

## Future Improvements
- [ ] Support for Excel files (.xlsx)
- [ ] Parquet and HDF5 format support
- [ ] SQL database integration
- [ ] Web UI dashboard
- [ ] Distributed processing (Spark)
- [ ] Machine learning anomaly detection
- [ ] Data profiling visualization
- [ ] Integration with Great Expectations
- [ ] Apache Airflow integration
- [ ] Cloud storage support (S3, GCS)

## License
MIT License - See LICENSE file for details

## Contact
**Author**: Sai Praneetha Nissankararao  
**Email**: nmsaipraneetha@gmail.com  
**GitHub**: [@NMSP19](https://github.com/NMSP19)

---

**Last Updated**: March 2026  
**Status**: Active | **Contributions**: Welcome
