#!/usr/bin/env python3
"""
Example usage of the CSV to SQLite converter.
This script demonstrates various features of the converter.
"""

import sys
from pathlib import Path

# Add parent directory to path to import the module
sys.path.insert(0, str(Path(__file__).parent.parent))

from csv_to_sqlite import CSVToSQLiteConverter
import sqlite3


def example_1_basic_conversion():
    """Example 1: Basic conversion with automatic type detection."""
    print("\n" + "="*80)
    print("EXAMPLE 1: Basic Conversion")
    print("="*80)

    converter = CSVToSQLiteConverter(
        csv_path='examples/sample_sales.csv',
        db_path='examples/sales.db',
        table_name='orders'
    )

    # Perform conversion
    converter.convert()

    # Query the data
    converter.query_preview(limit=5)


def example_2_validation_and_schema():
    """Example 2: Data validation and schema inspection."""
    print("\n" + "="*80)
    print("EXAMPLE 2: Data Validation & Schema Inspection")
    print("="*80)

    converter = CSVToSQLiteConverter(
        csv_path='examples/sample_employees.csv',
        db_path='examples/employees.db',
        table_name='staff'
    )

    # Load and validate
    converter.load_csv()
    report = converter.validate_data()

    # Show detailed validation report
    print("\nValidation Report:")
    print(f"Total Rows: {report['total_rows']}")
    print(f"Total Columns: {report['total_columns']}")

    print("\nColumn Details:")
    for col, info in report['columns'].items():
        print(f"\n  {col}:")
        print(f"    - Nulls: {info['null_count']} ({info['null_percentage']:.1f}%)")
        print(f"    - Unique Values: {info['unique_values']}")
        print(f"    - Sample: {info['sample_values']}")

    # Detect and show schema
    converter.detect_column_types()
    converter.preview_schema()

    # Import data
    converter.import_data()


def example_3_custom_queries():
    """Example 3: Custom SQL queries on the created database."""
    print("\n" + "="*80)
    print("EXAMPLE 3: Custom SQL Queries")
    print("="*80)

    # Make sure we have data
    example_1_basic_conversion()

    # Connect and run custom queries
    conn = sqlite3.connect('examples/sales.db')
    cursor = conn.cursor()

    # Query 1: Total sales by product
    print("\nTotal quantity sold by product:")
    print("-" * 40)
    cursor.execute("""
        SELECT product, SUM(quantity) as total_qty, SUM(price * quantity) as revenue
        FROM orders
        GROUP BY product
        ORDER BY revenue DESC
    """)

    for row in cursor.fetchall():
        print(f"{row[0]:<20} Qty: {row[1]:<5} Revenue: ${row[2]:.2f}")

    # Query 2: Shipped vs not shipped
    print("\nOrder status:")
    print("-" * 40)
    cursor.execute("""
        SELECT shipped, COUNT(*) as count
        FROM orders
        GROUP BY shipped
    """)

    for row in cursor.fetchall():
        status = "Shipped" if row[0] else "Not Shipped"
        print(f"{status}: {row[1]} orders")

    conn.close()


def example_4_append_mode():
    """Example 4: Appending data to existing tables."""
    print("\n" + "="*80)
    print("EXAMPLE 4: Append Mode")
    print("="*80)

    # First, create initial table
    converter = CSVToSQLiteConverter(
        csv_path='examples/sample_sales.csv',
        db_path='examples/sales_append.db',
        table_name='orders'
    )
    converter.convert(if_exists='replace', preview=False)

    # Check row count
    conn = sqlite3.connect('examples/sales_append.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM orders")
    initial_count = cursor.fetchone()[0]
    print(f"Initial row count: {initial_count}")
    conn.close()

    # Now append the same data again
    print("\nAppending same data again...")
    converter2 = CSVToSQLiteConverter(
        csv_path='examples/sample_sales.csv',
        db_path='examples/sales_append.db',
        table_name='orders'
    )
    converter2.convert(if_exists='append', preview=False)

    # Check new row count
    conn = sqlite3.connect('examples/sales_append.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM orders")
    final_count = cursor.fetchone()[0]
    print(f"Final row count: {final_count}")
    print(f"Rows added: {final_count - initial_count}")
    conn.close()


def main():
    """Run all examples."""
    print("\n" + "="*80)
    print("CSV TO SQLITE CONVERTER - EXAMPLE USAGE")
    print("="*80)

    try:
        example_1_basic_conversion()
        example_2_validation_and_schema()
        example_3_custom_queries()
        example_4_append_mode()

        print("\n" + "="*80)
        print("ALL EXAMPLES COMPLETED SUCCESSFULLY!")
        print("="*80)
        print("\nGenerated databases:")
        print("  - examples/sales.db")
        print("  - examples/employees.db")
        print("  - examples/sales_append.db")
        print("\nYou can now query these databases with SQLite tools or Python.")

    except Exception as e:
        print(f"\n✗ Error running examples: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
