# Met Data Analysis

A personal CLI tool for querying and analyzing the Metropolitan Museum of Art's open access dataset.

## What is this?

Quick utility for exploring the Met's 470,000+ artwork records. Built for personal data exploration and analysis workflows.

## Getting Started

1. **Setup with uv:**
   ```bash
   uv sync
   ```

2. **Basic usage:**
   ```bash
   # See all available operations
   uv run main.py

   # Chunk data by department
   uv run main.py chunk department

   # Find unique records by field
   uv run main.py query unique --fields Department
   ```

## Available Operations

- **chunk**: Split dataset by size, department, artist, or year ranges
- **query**: Search and extract records (unique combinations, etc.)

## Data

The tool processes `data/MetObjects.csv` - the Met's complete open access dataset. Operations output to `chunks/` or specified directories.

For more details, see `CLAUDE.md`.