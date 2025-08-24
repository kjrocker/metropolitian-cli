# Metropolitan Museum CLI Tool Architecture

## Overview

This CLI tool provides a comprehensive interface for chunking, querying, and manipulating the Metropolitan Museum of Art's open access dataset. The architecture is designed to be modular, extensible, and efficient for handling large-scale art data operations.

## Core Design Principles

1. **Modularity**: Each operation is implemented as a separate, pluggable component
2. **Extensibility**: New operations can be easily added without modifying core infrastructure
3. **Performance**: Efficient handling of large datasets through streaming and chunking
4. **Type Safety**: Strong typing throughout the codebase for reliability
5. **CLI-First**: Intuitive command-line interface with rich help and validation

## Project Structure

```
met-data-analysis/
├── main.py                 # CLI entry point and command router
├── pyproject.toml          # Project configuration and dependencies
├── src/
│   ├── core/               # Core infrastructure
│   │   ├── __init__.py
│   │   ├── cli.py          # CLI framework and command registration
│   │   ├── config.py       # Configuration management
│   │   ├── data_loader.py  # Data loading and caching utilities
│   │   └── utils.py        # Common utilities
│   ├── operations/         # Operation implementations
│   │   ├── __init__.py
│   │   ├── base.py         # Base operation class
│   │   ├── chunk/          # Chunking operations
│   │   ├── query/          # Query operations
│   │   ├── transform/      # Data transformation operations
│   │   ├── export/         # Export operations
│   │   └── analyze/        # Analysis operations
│   └── models/             # Data models and schemas
│       ├── __init__.py
│       ├── artwork.py      # Artwork data model
│       └── schema.py       # Schema definitions
├── data/                   # Data directory
│   ├── MetObjects.csv      # Source dataset
│   └── SCHEMA.md          # Data schema documentation
├── tests/                  # Test suite
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   └── fixtures/          # Test data and fixtures
└── docs/                  # Additional documentation
    └── operations/        # Per-operation documentation
```

## Core Components

### 1. CLI Framework (`src/core/cli.py`)

The CLI framework provides:
- Command registration and routing
- Argument parsing and validation
- Help generation
- Error handling and logging
- Plugin discovery for operations

```python
class CliManager:
    def register_operation(self, operation_class)
    def parse_args(self, args)
    def execute_command(self, command, args)
```

### 2. Operation Base Class (`src/operations/base.py`)

All operations inherit from a base class that provides:
- Standard interface for configuration
- Input/output handling
- Progress tracking
- Error management
- Metadata collection

```python
class BaseOperation:
    def __init__(self, config: Config)
    def validate_args(self, args: dict) -> bool
    def execute(self, args: dict) -> OperationResult
    def get_help(self) -> str
```

### 3. Data Models (`src/models/`)

Strong typing for artwork data:
- Artwork model with all Met schema fields
- Validation and type conversion
- Serialization/deserialization
- Query interfaces

### 4. Configuration Management (`src/core/config.py`)

Centralized configuration handling:
- Environment variables
- Configuration files
- Command-line overrides
- Default values

## Operation Categories

### Chunking Operations (`src/operations/chunk/`)

Break large datasets into manageable pieces:
- **SizeChunker**: Split by number of records
- **TemporalChunker**: Split by time periods
- **DepartmentChunker**: Split by museum department
- **GeographicChunker**: Split by geographic regions

### Query Operations (`src/operations/query/`)

Search and filter the dataset:
- **BasicQuery**: Simple field-based queries
- **DateRangeQuery**: Query by date ranges
- **TextSearch**: Full-text search across fields
- **ArtistQuery**: Artist-focused queries
- **AdvancedQuery**: Complex multi-field queries with joins

### Transform Operations (`src/operations/transform/`)

Modify and enrich data:
- **Normalizer**: Clean and standardize data
- **Enricher**: Add computed fields and metadata
- **Deduplicator**: Remove duplicate records
- **FieldMapper**: Rename and restructure fields

### Export Operations (`src/operations/export/`)

Output data in various formats:
- **CsvExporter**: Export to CSV format
- **JsonExporter**: Export to JSON format
- **ParquetExporter**: Export to Parquet for analytics
- **ApiExporter**: Push data to external APIs

### Analysis Operations (`src/operations/analyze/`)

Generate insights and statistics:
- **SummaryStats**: Basic statistical summaries
- **TemporalAnalysis**: Time-based analysis
- **GeographicAnalysis**: Geographic distribution analysis
- **ArtistAnalysis**: Artist-focused analytics

## CLI Interface Design

### Command Structure

```bash
# General pattern
met-cli <operation> <subcommand> [options] [arguments]

# Examples
met-cli chunk size --records 1000 --output chunks/
met-cli query artist --name "Picasso" --format json
met-cli transform normalize --fields title,artist --output clean.csv
met-cli analyze temporal --start-year 1800 --end-year 1900
met-cli export json --query "department='Paintings'" --output paintings.json
```

### Global Options

- `--config`: Configuration file path
- `--data-source`: Override default data source
- `--verbose`: Verbose logging
- `--dry-run`: Preview operation without execution
- `--output`: Output file or directory
- `--format`: Output format (csv, json, parquet)

## Data Processing Pipeline

1. **Input Validation**: Validate arguments and data sources
2. **Data Loading**: Load and cache data efficiently
3. **Processing**: Execute the requested operation
4. **Output Generation**: Format and write results
5. **Cleanup**: Clean up temporary resources

## Performance Considerations

### Memory Management
- Stream processing for large datasets
- Configurable chunk sizes
- Memory usage monitoring
- Garbage collection optimization

### Caching Strategy
- Cache parsed data models
- Index frequently queried fields
- Persistent caching for expensive operations
- Cache invalidation on data updates

### Parallelization
- Multi-threaded processing where applicable
- Async I/O for external API calls
- Batch processing for bulk operations

## Extension Points

### Adding New Operations

1. Create operation class inheriting from `BaseOperation`
2. Implement required methods (`validate_args`, `execute`, `get_help`)
3. Add operation to appropriate category directory
4. Register operation in `__init__.py`
5. Add tests and documentation

### Custom Data Sources

1. Implement data loader interface
2. Register loader with configuration system
3. Add validation for new data formats

### Output Formats

1. Implement exporter interface
2. Add format to export operations
3. Update CLI argument parsing

## Testing Strategy

- **Unit Tests**: Test individual operations and utilities
- **Integration Tests**: Test full command workflows
- **Performance Tests**: Benchmark with large datasets
- **Validation Tests**: Verify output correctness

## Documentation

- Operation-specific documentation in `docs/operations/`
- Auto-generated CLI help from operation classes
- Example workflows and common use cases
- API reference for extending the tool

## Dependencies

### Core Dependencies
- `click`: CLI framework
- `pandas`: Data manipulation
- `pydantic`: Data validation and serialization
- `rich`: Rich terminal output

### Optional Dependencies
- `pyarrow`: Parquet support
- `requests`: API integration
- `matplotlib/seaborn`: Visualization
- `scipy/numpy`: Advanced analytics