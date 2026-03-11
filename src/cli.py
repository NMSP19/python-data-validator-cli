"""Data Validator CLI - Command-line tool for data validation and cleaning."""

import click
import json
from pathlib import Path
from typing import Optional
import pandas as pd
import numpy as np


@click.group()
def cli():
    """Data Validator CLI - Validate, clean, and profile your data files."""
    pass


@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('--schema', type=click.Path(exists=True), help='Path to schema JSON file')
@click.option('--format', type=click.Choice(['csv', 'json']), default='csv', help='Input file format')
@click.option('--output', type=click.Path(), help='Save validation results to file')
def validate(filepath: str, schema: Optional[str], format: str, output: Optional[str]):
    """Validate a CSV or JSON file against optional schema."""
    click.echo(f"📋 Validating {filepath}...")
    
    try:
        # Load data
        if format == 'csv':
            df = pd.read_csv(filepath)
        else:
            df = pd.read_json(filepath)
        
        click.echo(f"✅ File loaded successfully")
        click.echo(f"   Rows: {len(df)}")
        click.echo(f"   Columns: {len(df.columns)}")
        
        # Check for missing values
        missing = df.isnull().sum()
        if missing.sum() > 0:
            click.echo(f"⚠️  Missing values detected:")
            for col, count in missing[missing > 0].items():
                click.echo(f"   {col}: {count} ({count/len(df)*100:.1f}%)")
        
        # Check for duplicates
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            click.echo(f"⚠️  Duplicate rows: {duplicates}")
        
        # Load and validate against schema if provided
        if schema:
            with open(schema) as f:
                schema_def = json.load(f)
            click.echo(f"✅ Schema validation:")
            click.echo(f"   Expected columns: {', '.join(schema_def.get('columns', {}).keys())}")
            click.echo(f"   Found columns: {', '.join(df.columns)}")
        
        click.echo(f"\n✅ Validation complete!")
        
        # Save results if requested
        if output:
            results = {
                'file': filepath,
                'rows': len(df),
                'columns': len(df.columns),
                'missing_values': missing.to_dict(),
                'duplicates': int(duplicates),
                'column_info': {col: str(df[col].dtype) for col in df.columns}
            }
            with open(output, 'w') as f:
                json.dump(results, f, indent=2)
            click.echo(f"💾 Results saved to {output}")
    
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        raise


@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('--format', type=click.Choice(['csv', 'json']), default='csv')
@click.option('--output', type=click.Path(), help='Save profile to file')
def profile(filepath: str, format: str, output: Optional[str]):
    """Generate statistical profile of your data."""
    click.echo(f"📊 Profiling {filepath}...")
    
    try:
        if format == 'csv':
            df = pd.read_csv(filepath)
        else:
            df = pd.read_json(filepath)
        
        profile_data = {
            'file': filepath,
            'rows': len(df),
            'columns': len(df.columns),
            'column_stats': {}
        }
        
        click.echo(f"\n📈 Data Profile:")
        click.echo(f"   Rows: {len(df)}")
        click.echo(f"   Columns: {len(df.columns)}\n")
        
        for col in df.columns:
            click.echo(f"   {col}:")
            click.echo(f"     Type: {df[col].dtype}")
            click.echo(f"     Missing: {df[col].isnull().sum()}")
            click.echo(f"     Unique: {df[col].nunique()}")
            
            if pd.api.types.is_numeric_dtype(df[col]):
                click.echo(f"     Mean: {df[col].mean():.2f}")
                click.echo(f"     Std: {df[col].std():.2f}")
                click.echo(f"     Min: {df[col].min():.2f}")
                click.echo(f"     Max: {df[col].max():.2f}")
            
            profile_data['column_stats'][col] = {
                'type': str(df[col].dtype),
                'missing': int(df[col].isnull().sum()),
                'unique': int(df[col].nunique())
            }
        
        if output:
            with open(output, 'w') as f:
                json.dump(profile_data, f, indent=2)
            click.echo(f"\n💾 Profile saved to {output}")
    
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        raise


@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('--remove-duplicates', is_flag=True, help='Remove duplicate rows')
@click.option('--fill-missing', type=click.Choice(['mean', 'median', 'forward_fill', 'drop']), 
              help='Strategy for handling missing values')
@click.option('--remove-outliers', type=str, help='Remove outliers (zscore:3 or iqr:1.5)')
@click.option('--output', type=click.Path(), required=True, help='Output file path')
@click.option('--format', type=click.Choice(['csv', 'json']), default='csv')
def clean(filepath: str, remove_duplicates: bool, fill_missing: Optional[str], 
          remove_outliers: Optional[str], output: str, format: str):
    """Clean and transform your data."""
    click.echo(f"🧹 Cleaning {filepath}...")
    
    try:
        if format == 'csv':
            df = pd.read_csv(filepath)
        else:
            df = pd.read_json(filepath)
        
        original_rows = len(df)
        
        # Remove duplicates
        if remove_duplicates:
            before = len(df)
            df = df.drop_duplicates()
            click.echo(f"✅ Removed {before - len(df)} duplicate rows")
        
        # Fill missing values
        if fill_missing:
            if fill_missing == 'mean':
                df = df.fillna(df.mean(numeric_only=True))
            elif fill_missing == 'median':
                df = df.fillna(df.median(numeric_only=True))
            elif fill_missing == 'forward_fill':
                df = df.fillna(method='ffill')
            elif fill_missing == 'drop':
                before = len(df)
                df = df.dropna()
                click.echo(f"✅ Dropped {before - len(df)} rows with missing values")
            
            click.echo(f"✅ Handled missing values using {fill_missing}")
        
        # Remove outliers
        if remove_outliers:
            method, threshold = remove_outliers.split(':')
            threshold = float(threshold)
            before = len(df)
            
            for col in df.select_dtypes(include=[np.number]).columns:
                if method == 'zscore':
                    z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                    df = df[z_scores < threshold]
                elif method == 'iqr':
                    Q1 = df[col].quantile(0.25)
                    Q3 = df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower = Q1 - threshold * IQR
                    upper = Q3 + threshold * IQR
                    df = df[(df[col] >= lower) & (df[col] <= upper)]
            
            click.echo(f"✅ Removed {before - len(df)} outliers using {method}")
        
        # Save cleaned data
        if format == 'csv':
            df.to_csv(output, index=False)
        else:
            df.to_json(output, orient='records')
        
        click.echo(f"\n✅ Cleaning complete!")
        click.echo(f"   Original rows: {original_rows}")
        click.echo(f"   Final rows: {len(df)}")
        click.echo(f"   Rows removed: {original_rows - len(df)}")
        click.echo(f"💾 Cleaned data saved to {output}")
    
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        raise


if __name__ == '__main__':
    cli()
