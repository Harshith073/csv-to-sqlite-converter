#!/usr/bin/env python3
"""
Command-line interface for CSV to SQLite converter.
"""

import argparse
import sys
import sqlite3
import pandas as pd
from pathlib import Path
from csv_to_sqlite import CSVToSQLiteConverter
from tabulate import tabulate


def query_database(db_path: str, table_name: str, limit: int = 10):
    """Query and preview data from a database table."""
    conn = sqlite3.connect(db_path)
    try:
        query = f"SELECT * FROM {table_name} LIMIT {limit}"
        df = pd.read_sql_query(query, conn)

        print(f"\nPreviewing first {limit} rows from '{table_name}':")
        print("="*80)
        print(df.to_string())
        print("="*80)

        return df
    finally:
        conn.close()


def show_table_info(db_path: str, table_name: str):
    """Show table schema information."""
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        info = cursor.fetchall()

        print(f"\nTable Info: {table_name}")
        print("="*80)
        headers = ['ID', 'Name', 'Type', 'NotNull', 'Default', 'PK']
        print(tabulate(info, headers=headers, tablefmt='grid'))
        print("="*80)

        return info
    finally:
        conn.close()


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Convert CSV files to SQLite databases with automatic type detection',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic conversion
  python cli.py data.csv output.db

  # Specify custom table name
  python cli.py data.csv output.db --table my_table

  # Append to existing table
  python cli.py data.csv output.db --mode append

  # Query existing database
  python cli.py --query output.db my_table --limit 20

  # Show table schema
  python cli.py --info output.db my_table
        """
    )

    # Main arguments
    parser.add_argument('csv_file', nargs='?', help='Path to CSV file to import')
    parser.add_argument('db_file', nargs='?', help='Path to SQLite database file')

    # Optional arguments
    parser.add_argument('-t', '--table', help='Table name (defaults to CSV filename)')
    parser.add_argument('-m', '--mode', choices=['replace', 'append', 'fail'],
                        default='replace',
                        help='What to do if table exists (default: replace)')
    parser.add_argument('--no-preview', action='store_true',
                        help='Skip schema preview before import')
    parser.add_argument('--batch-size', type=int, default=1000,
                        help='Batch size for inserts (default: 1000)')

    # Query mode
    parser.add_argument('-q', '--query', metavar='DB_FILE',
                        help='Query mode: preview data from existing database')
    parser.add_argument('--limit', type=int, default=10,
                        help='Number of rows to show in query mode (default: 10)')

    # Info mode
    parser.add_argument('-i', '--info', metavar='DB_FILE',
                        help='Info mode: show table schema from existing database')

    args = parser.parse_args()

    try:
        # Query mode
        if args.query:
            if not args.csv_file:  # In query mode, csv_file is actually the table name
                print("Error: Table name required for query mode")
                print("Usage: python cli.py --query DATABASE.db TABLE_NAME")
                sys.exit(1)

            db_path = Path(args.query)
            if not db_path.exists():
                print(f"Error: Database not found: {db_path}")
                sys.exit(1)

            table_name = args.csv_file
            query_database(str(db_path), table_name, limit=args.limit)

        # Info mode
        elif args.info:
            if not args.csv_file:  # In info mode, csv_file is actually the table name
                print("Error: Table name required for info mode")
                print("Usage: python cli.py --info DATABASE.db TABLE_NAME")
                sys.exit(1)

            db_path = Path(args.info)
            if not db_path.exists():
                print(f"Error: Database not found: {db_path}")
                sys.exit(1)

            table_name = args.csv_file
            show_table_info(str(db_path), table_name)

        # Convert mode
        else:
            if not args.csv_file or not args.db_file:
                parser.print_help()
                sys.exit(1)

            csv_path = Path(args.csv_file)
            if not csv_path.exists():
                print(f"Error: CSV file not found: {csv_path}")
                sys.exit(1)

            converter = CSVToSQLiteConverter(
                str(csv_path),
                args.db_file,
                args.table
            )

            converter.convert(
                if_exists=args.mode,
                preview=not args.no_preview
            )

            # Show query preview after import
            print("\n")
            converter.query_preview(limit=5)

        print("\n✓ Operation completed successfully!")

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)

    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
