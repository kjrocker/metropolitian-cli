# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a CLI tool for processing the Metropolitan Museum of Art's open access dataset (470,000+ records, 330MB CSV). The tool provides chunking, querying, transformation, analysis, and export operations for the MetObjects.csv dataset.

## Common Commands

### Running the CLI
```bash
# Basic usage
uv run main.py <category> <operation> [options]

# Available operations
uv run main.py chunk size --records 1000 --output chunks/
uv run main.py chunk department --output departments/

uv sync
```

### Development Setup
The project uses pandas for efficient processing of large CSV files and follows a modular operation-based architecture.

## Architecture Overview

### Core Design Pattern
The tool follows a **plugin-based operation architecture** where each operation is a self-contained class:

1. **Entry Point**: `main.py` → `CliManager` handles command routing
2. **Operation Registration**: All operations auto-register in `src/core/cli.py._register_operations()`
3. **Base Class Pattern**: All operations inherit from `BaseOperation` with required methods:
   - `validate_args()` - Input validation
   - `execute()` - Main operation logic  
   - `get_help()` - Command documentation

### Key Components

**CLI Framework** (`src/core/cli.py`)
- Command parsing and routing using category:operation pattern
- Automatic operation discovery and registration
- Argument parsing converts `--key value` to dictionary format

**Configuration** (`src/core/config.py`)
- Environment variable support (MET_CLI_*)
- Default paths and settings
- Overrideable config per operation

**Operation Categories** (in `src/operations/`):
- `chunk/` - Data splitting (size, department)
- `query/` - Search and filtering
- `transform/` - Data modification
- `export/` - Format conversion
- `analyze/` - Statistics and insights

### Data Processing Approach
- **Primary Dataset**: `data/MetObjects.csv` (470K records)
- **Library**: pandas with `low_memory=False` for efficient large file handling
- **Memory Pattern**: Load full dataset, process in chunks/groups, write results
- **Schema**: 80+ fields including Department, Artist, Object Date, etc. (see `data/SCHEMA.md`)

## Adding New Operations

1. Create operation class in appropriate category directory:
```python
class NewOperation(BaseOperation):
    def validate_args(self, args: Dict[str, Any]) -> bool:
        # Handle help request FIRST
        if 'help' in args:
            print(self.get_help())
            return False
        
        # Implement validation logic
        # Set defaults, validate required args, check file paths
    
    def execute(self, args: Dict[str, Any]) -> OperationResult:
        # Implement main logic using pandas
    
    def get_help(self) -> str:
        # Return comprehensive help text with usage, arguments, examples
```

2. Register in `src/core/cli.py._register_operations()`:
```python
from ..operations.category.new_op import NewOperation
self.register_operation("category", "name", NewOperation)
```

3. Follow the pandas-based pattern for CSV processing - avoid raw file operations for the large MetObjects.csv file.

## Help System Requirements

All operations must support comprehensive help functionality:

### **Required Help Support**:
- **Category-level**: `uv run main.py <category>` and `uv run main.py <category> --help`
- **Operation-level**: `uv run main.py <category> <operation> --help`

### **Implementation Pattern**:
```python
def validate_args(self, args: Dict[str, Any]) -> bool:
    # ALWAYS handle help first before any other validation
    if 'help' in args:
        print(self.get_help())
        return False
    # ... rest of validation
```

### **Help Content Standards**:
- Clear usage syntax with required/optional arguments
- Comprehensive description of operation behavior  
- Practical examples showing common use cases
- Default values for all optional parameters
- File path conventions and output directory structure

## Important Notes

- The MetObjects.csv is 330MB with 470K records - always use pandas for processing
- Department chunking creates separate files per museum department (19 departments)
- Operations should provide progress feedback for long-running processes
- All operations return `OperationResult` with success/error status
- File paths default to `data/MetObjects.csv` input and `chunks/<category>` output directories