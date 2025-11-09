# CSV to SQLite Converter

A data transformation tool that automates importing CSV datasets into structured SQLite databases. It automatically detects column types, creates tables, and validates data integrity. Users can preview the database schema and query data immediately after import.

Built with Python's pandas and sqlite3 libraries, this project is a practical resource for data engineers, researchers, and analysts who need to move from flat files to relational storage efficiently, all while remaining offline.

## Features

- **Automatic Type Detection**: Intelligently detects appropriate SQLite data types (INTEGER, REAL, TEXT) for each column
- **Data Validation**: Validates data integrity and reports statistics including null counts, unique values, and sample data
- **Schema Preview**: Displays a formatted preview of the database schema before import
- **Flexible Import Modes**: Supports replace, append, and fail modes for handling existing tables
- **Batch Processing**: Efficiently imports large datasets using configurable batch sizes
- **Query Interface**: Preview and query imported data directly
- **CLI & Library**: Use as a command-line tool or import as a Python library
- **Offline First**: No external API dependencies - runs completely offline

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/csv-to-sqlite-converter.git
cd csv-to-sqlite-converter
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

### Command Line Interface

**Basic conversion:**
```bash
python cli.py data.csv output.db
```

**Specify custom table name:**
```bash
python cli.py data.csv output.db --table my_table
```

**Append to existing table:**
```bash
python cli.py data.csv output.db --mode append
```

**Query existing database:**
```bash
python cli.py --query output.db my_table --limit 20
```

**Show table schema:**
```bash
python cli.py --info output.db my_table
```

### Python Library

**Simple one-line conversion:**
```python
from csv_to_sqlite import convert_csv_to_sqlite

convert_csv_to_sqlite('data.csv', 'output.db')
```

**Advanced usage with full control:**
```python
from csv_to_sqlite import CSVToSQLiteConverter

# Initialize converter
converter = CSVToSQLiteConverter(
    csv_path='data.csv',
    db_path='output.db',
    table_name='my_table'
)

# Load and validate data
converter.load_csv()
converter.validate_data()

# Preview schema before import
converter.preview_schema()

# Import data
converter.import_data(if_exists='replace')

# Query the data
converter.query_preview(limit=10)
```

## Examples

The `examples/` directory contains sample CSV files and a comprehensive example script:

```bash
python examples/example_usage.py
```

This will demonstrate:
- Basic conversion with automatic type detection
- Data validation and schema inspection
- Custom SQL queries on created databases
- Append mode for incremental imports

## Type Detection

The converter automatically detects appropriate SQLite types:

| Pandas Type | SQLite Type | Notes |
|-------------|-------------|-------|
| int64 | INTEGER | Whole numbers |
| float64 | REAL | Decimal numbers |
| bool | INTEGER | Stored as 0/1 |
| datetime64 | TEXT | ISO format strings |
| object/string | TEXT | Text data |

The tool also attempts to infer numeric types from string columns when appropriate.

## Schema Preview

Before importing, the tool displays a detailed schema preview:

```
================================================================================
SCHEMA PREVIEW: sales
================================================================================
+-------------+--------------+--------------+---------+----------------+
| Column      | SQLite Type  | Pandas Type  | Null %  | Unique Values  |
+=============+==============+==============+=========+================+
| order_id    | INTEGER      | int64        | 0.0%    | 10             |
+-------------+--------------+--------------+---------+----------------+
| customer    | TEXT         | object       | 0.0%    | 10             |
+-------------+--------------+--------------+---------+----------------+
| product     | TEXT         | object       | 0.0%    | 9              |
+-------------+--------------+--------------+---------+----------------+
| quantity    | INTEGER      | int64        | 0.0%    | 5              |
+-------------+--------------+--------------+---------+----------------+
| price       | REAL         | float64      | 0.0%    | 9              |
+-------------+--------------+--------------+---------+----------------+
| order_date  | TEXT         | object       | 0.0%    | 9              |
+-------------+--------------+--------------+---------+----------------+
| shipped     | TEXT         | object       | 0.0%    | 2              |
+-------------+--------------+--------------+---------+----------------+

Total Rows: 10
================================================================================
```

## Data Validation

The validation report includes:
- Total row and column counts
- Null value counts and percentages
- Number of unique values per column
- Sample values from each column
- Data type information

## CLI Options

```
usage: cli.py [-h] [-t TABLE] [-m {replace,append,fail}] [--no-preview]
              [--batch-size BATCH_SIZE] [-q DB_FILE] [--limit LIMIT]
              [-i DB_FILE]
              [csv_file] [db_file]

positional arguments:
  csv_file              Path to CSV file to import
  db_file               Path to SQLite database file

optional arguments:
  -h, --help            Show this help message and exit
  -t TABLE, --table TABLE
                        Table name (defaults to CSV filename)
  -m {replace,append,fail}, --mode {replace,append,fail}
                        What to do if table exists (default: replace)
  --no-preview          Skip schema preview before import
  --batch-size BATCH_SIZE
                        Batch size for inserts (default: 1000)
  -q DB_FILE, --query DB_FILE
                        Query mode: preview data from existing database
  --limit LIMIT         Number of rows to show in query mode (default: 10)
  -i DB_FILE, --info DB_FILE
                        Info mode: show table schema from existing database
```

## Use Cases

### Data Analysis
Convert CSV exports from various tools into SQLite for SQL-based analysis:
```bash
python cli.py analytics_export.csv analysis.db
```

### Data Migration
Move data from spreadsheets to a database:
```bash
python cli.py legacy_data.csv modern_db.db --table legacy_records
```

### ETL Pipelines
Integrate into data processing workflows:
```python
from csv_to_sqlite import CSVToSQLiteConverter

converter = CSVToSQLiteConverter('daily_data.csv', 'warehouse.db')
converter.convert(if_exists='append')
```

### Research & Academia
Manage research datasets with SQL:
```bash
python cli.py experiment_results.csv research.db --table results_2024
```

## Advanced Features

### Custom CSV Reading
Pass additional arguments to pandas.read_csv():
```python
converter = CSVToSQLiteConverter('data.csv', 'output.db')
converter.load_csv(sep=';', encoding='latin-1', skiprows=2)
converter.convert()
```

### Batch Size Configuration
For very large files, adjust batch size:
```bash
python cli.py large_file.csv output.db --batch-size 5000
```

### Querying Created Databases
After import, use standard SQLite tools:
```bash
sqlite3 output.db "SELECT * FROM my_table WHERE column > 100"
```

Or use Python:
```python
import sqlite3
conn = sqlite3.connect('output.db')
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM my_table")
print(cursor.fetchone()[0])
```

## Project Structure

```
csv-to-sqlite-converter/
├── csv_to_sqlite.py        # Core converter library
├── cli.py                  # Command-line interface
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── .gitignore             # Git ignore rules
└── examples/
    ├── sample_sales.csv   # Example sales data
    ├── sample_employees.csv  # Example employee data
    └── example_usage.py   # Example scripts
```

## Requirements

- Python 3.7+
- pandas >= 2.0.0
- numpy >= 1.24.0
- tabulate >= 0.9.0

## Performance

The tool handles large datasets efficiently:
- **Small files** (<10MB): Instant conversion
- **Medium files** (10-100MB): Seconds to minutes
- **Large files** (>100MB): Processes in batches to manage memory

## Error Handling

The tool includes robust error handling:
- Missing file detection
- Automatic encoding fallback (UTF-8 → Latin-1)
- Type conversion safety
- Transaction rollback on failures

## Contributing

Contributions are welcome! Areas for enhancement:
- Additional data type detection (dates, JSON, etc.)
- Primary key detection
- Index creation
- Constraint validation
- Progress bars for large imports
- GUI interface

## License

MIT License - feel free to use in your projects!

## Author

Built for data engineers, researchers, and analysts who need efficient CSV to SQLite conversion.

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Happy data converting! 🚀**
