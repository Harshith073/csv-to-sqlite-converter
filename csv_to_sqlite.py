"""
CSV to SQLite Converter
A data transformation tool that automates importing CSV datasets into structured SQLite databases.
"""

import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from tabulate import tabulate


class CSVToSQLiteConverter:
    """
    Converter class that handles CSV to SQLite transformations with automatic
    type detection, validation, and schema preview capabilities.
    """

    def __init__(self, csv_path: str, db_path: str, table_name: Optional[str] = None):
        """
        Initialize the converter.

        Args:
            csv_path: Path to the CSV file
            db_path: Path to the SQLite database file
            table_name: Optional table name (defaults to CSV filename)
        """
        self.csv_path = Path(csv_path)
        self.db_path = Path(db_path)

        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")

        # Use CSV filename as table name if not provided
        self.table_name = table_name or self.csv_path.stem.replace('-', '_').replace(' ', '_')

        self.df: Optional[pd.DataFrame] = None
        self.schema: Optional[Dict[str, str]] = None
        self.validation_report: Optional[Dict] = None

    def load_csv(self, **kwargs) -> pd.DataFrame:
        """
        Load CSV file into a pandas DataFrame.

        Args:
            **kwargs: Additional arguments to pass to pd.read_csv()

        Returns:
            Loaded DataFrame
        """
        print(f"Loading CSV from: {self.csv_path}")

        # Default settings for robust CSV reading
        default_kwargs = {
            'encoding': 'utf-8',
            'low_memory': False
        }
        default_kwargs.update(kwargs)

        try:
            self.df = pd.read_csv(self.csv_path, **default_kwargs)
            print(f"✓ Loaded {len(self.df)} rows and {len(self.df.columns)} columns")
            return self.df
        except UnicodeDecodeError:
            # Try alternative encoding
            print("UTF-8 decoding failed, trying latin-1...")
            default_kwargs['encoding'] = 'latin-1'
            self.df = pd.read_csv(self.csv_path, **default_kwargs)
            print(f"✓ Loaded {len(self.df)} rows and {len(self.df.columns)} columns")
            return self.df

    def detect_column_types(self) -> Dict[str, str]:
        """
        Automatically detect appropriate SQLite types for each column.

        Returns:
            Dictionary mapping column names to SQLite types
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load_csv() first.")

        print("\nDetecting column types...")
        schema = {}

        for col in self.df.columns:
            dtype = self.df[col].dtype

            # Check for integer types
            if pd.api.types.is_integer_dtype(dtype):
                schema[col] = 'INTEGER'

            # Check for float types
            elif pd.api.types.is_float_dtype(dtype):
                schema[col] = 'REAL'

            # Check for boolean types
            elif pd.api.types.is_bool_dtype(dtype):
                schema[col] = 'INTEGER'  # SQLite stores booleans as 0/1

            # Check for datetime types
            elif pd.api.types.is_datetime64_any_dtype(dtype):
                schema[col] = 'TEXT'  # Store as ISO format strings

            # Default to TEXT for object/string types
            else:
                # Try to infer if it's actually a number stored as string
                non_null = self.df[col].dropna()
                if len(non_null) > 0:
                    try:
                        pd.to_numeric(non_null.head(100))
                        # If successful, it's likely numeric
                        if all(non_null.head(100).astype(str).str.contains(r'^\d+$', na=False)):
                            schema[col] = 'INTEGER'
                        else:
                            schema[col] = 'REAL'
                    except (ValueError, TypeError):
                        schema[col] = 'TEXT'
                else:
                    schema[col] = 'TEXT'

        self.schema = schema
        print(f"✓ Detected types for {len(schema)} columns")
        return schema

    def validate_data(self) -> Dict:
        """
        Validate data integrity and report statistics.

        Returns:
            Dictionary with validation report
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load_csv() first.")

        print("\nValidating data integrity...")

        report = {
            'total_rows': len(self.df),
            'total_columns': len(self.df.columns),
            'columns': {}
        }

        for col in self.df.columns:
            col_data = self.df[col]
            null_count = col_data.isna().sum()
            unique_count = col_data.nunique()

            col_report = {
                'null_count': int(null_count),
                'null_percentage': float(null_count / len(self.df) * 100),
                'unique_values': int(unique_count),
                'dtype': str(col_data.dtype)
            }

            # Add sample values
            sample_values = col_data.dropna().head(3).tolist()
            col_report['sample_values'] = sample_values

            report['columns'][col] = col_report

        self.validation_report = report
        print(f"✓ Validation complete")
        return report

    def preview_schema(self) -> str:
        """
        Display a preview of the database schema.

        Returns:
            Formatted schema preview string
        """
        if self.schema is None:
            self.detect_column_types()

        if self.validation_report is None:
            self.validate_data()

        print("\n" + "="*80)
        print(f"SCHEMA PREVIEW: {self.table_name}")
        print("="*80)

        # Prepare table data
        table_data = []
        for col, sql_type in self.schema.items():
            col_info = self.validation_report['columns'][col]
            table_data.append([
                col,
                sql_type,
                col_info['dtype'],
                f"{col_info['null_percentage']:.1f}%",
                col_info['unique_values']
            ])

        headers = ['Column', 'SQLite Type', 'Pandas Type', 'Null %', 'Unique Values']
        schema_table = tabulate(table_data, headers=headers, tablefmt='grid')

        print(schema_table)
        print(f"\nTotal Rows: {self.validation_report['total_rows']:,}")
        print("="*80)

        return schema_table

    def create_table(self, conn: sqlite3.Connection, if_exists: str = 'replace'):
        """
        Create SQLite table with detected schema.

        Args:
            conn: SQLite connection object
            if_exists: What to do if table exists ('replace', 'append', 'fail')
        """
        if self.schema is None:
            self.detect_column_types()

        cursor = conn.cursor()

        # Drop table if replace mode
        if if_exists == 'replace':
            cursor.execute(f"DROP TABLE IF EXISTS {self.table_name}")

        # Build CREATE TABLE statement
        columns_def = []
        for col, sql_type in self.schema.items():
            # Escape column names with backticks for special characters
            safe_col = f'`{col}`'
            columns_def.append(f"{safe_col} {sql_type}")

        create_stmt = f"""
        CREATE TABLE IF NOT EXISTS {self.table_name} (
            {', '.join(columns_def)}
        )
        """

        print(f"\nCreating table '{self.table_name}'...")
        cursor.execute(create_stmt)
        conn.commit()
        print(f"✓ Table created successfully")

    def import_data(self, if_exists: str = 'replace', batch_size: int = 1000):
        """
        Import CSV data into SQLite database.

        Args:
            if_exists: What to do if table exists ('replace', 'append', 'fail')
            batch_size: Number of rows to insert per batch

        Returns:
            Number of rows imported
        """
        if self.df is None:
            self.load_csv()

        if self.schema is None:
            self.detect_column_types()

        print(f"\nImporting data to: {self.db_path}")

        # Create database connection
        conn = sqlite3.connect(self.db_path)

        try:
            # Create table
            self.create_table(conn, if_exists)

            # Import data using pandas to_sql
            # This handles type conversions automatically
            self.df.to_sql(
                self.table_name,
                conn,
                if_exists='append',  # Table already created
                index=False,
                chunksize=batch_size
            )

            # Verify import
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {self.table_name}")
            row_count = cursor.fetchone()[0]

            print(f"✓ Successfully imported {row_count:,} rows")

            return row_count

        finally:
            conn.close()

    def query_preview(self, limit: int = 10) -> pd.DataFrame:
        """
        Query and preview data from the database.

        Args:
            limit: Number of rows to preview

        Returns:
            DataFrame with preview data
        """
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found: {self.db_path}")

        conn = sqlite3.connect(self.db_path)

        try:
            query = f"SELECT * FROM {self.table_name} LIMIT {limit}"
            df = pd.read_sql_query(query, conn)

            print(f"\nPreviewing first {limit} rows from '{self.table_name}':")
            print("="*80)
            print(df.to_string())
            print("="*80)

            return df

        finally:
            conn.close()

    def get_table_info(self) -> List[Tuple]:
        """
        Get table schema information from the database.

        Returns:
            List of tuples with column information
        """
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found: {self.db_path}")

        conn = sqlite3.connect(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute(f"PRAGMA table_info({self.table_name})")
            info = cursor.fetchall()

            print(f"\nTable Info: {self.table_name}")
            print("="*80)
            headers = ['ID', 'Name', 'Type', 'NotNull', 'Default', 'PK']
            print(tabulate(info, headers=headers, tablefmt='grid'))
            print("="*80)

            return info

        finally:
            conn.close()

    def convert(self, if_exists: str = 'replace', preview: bool = True) -> int:
        """
        Complete conversion workflow: load, validate, and import.

        Args:
            if_exists: What to do if table exists ('replace', 'append', 'fail')
            preview: Whether to show schema preview before import

        Returns:
            Number of rows imported
        """
        print("\n" + "="*80)
        print("CSV TO SQLITE CONVERTER")
        print("="*80)

        # Load CSV
        self.load_csv()

        # Validate data
        self.validate_data()

        # Show schema preview if requested
        if preview:
            self.preview_schema()

        # Import data
        row_count = self.import_data(if_exists=if_exists)

        print("\n" + "="*80)
        print("CONVERSION COMPLETE!")
        print("="*80)
        print(f"Database: {self.db_path}")
        print(f"Table: {self.table_name}")
        print(f"Rows: {row_count:,}")

        return row_count


def convert_csv_to_sqlite(csv_path: str, db_path: str, table_name: Optional[str] = None,
                          if_exists: str = 'replace', preview: bool = True) -> int:
    """
    Convenience function to convert CSV to SQLite in one call.

    Args:
        csv_path: Path to CSV file
        db_path: Path to SQLite database
        table_name: Optional table name
        if_exists: What to do if table exists ('replace', 'append', 'fail')
        preview: Whether to show schema preview

    Returns:
        Number of rows imported
    """
    converter = CSVToSQLiteConverter(csv_path, db_path, table_name)
    return converter.convert(if_exists=if_exists, preview=preview)
