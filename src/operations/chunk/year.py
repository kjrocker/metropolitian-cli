"""
Year Chunker Operation

Splits datasets by year ranges. Objects with date ranges can belong to multiple
groups, and objects with ranges longer than a century are included in all 
relevant year groups.
"""

import os
import pandas as pd
from typing import Dict, Any, List, Tuple
from ..base import BaseOperation, OperationResult


class YearChunker(BaseOperation):
    """Split dataset by year ranges with overlapping support."""
    
    def validate_args(self, args: Dict[str, Any]) -> bool:
        """Validate arguments for year chunking."""
        # Handle help request
        if 'help' in args:
            print(self.get_help())
            return False
        
        # Set default group size if not provided
        if 'size' not in args:
            args['size'] = 100
        
        try:
            size = int(args['size'])
            if size <= 0:
                print("Error: Group size must be positive")
                return False
        except ValueError:
            print("Error: Size must be a valid integer")
            return False
        
        # Set default input file if not provided
        if 'input' not in args:
            args['input'] = 'data/MetObjects.csv'
        
        # Set default output directory if not provided
        if 'output' not in args:
            args['output'] = 'chunks/years/'
        
        # Check if input file exists
        if not os.path.exists(args['input']):
            print(f"Error: Input file '{args['input']}' does not exist")
            return False
        
        return True
    
    def execute(self, args: Dict[str, Any]) -> OperationResult:
        """Execute year-based chunking with overlap support."""
        input_file = args['input']
        output_dir = args['output']
        group_size = int(args['size'])
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            print(f"Loading dataset from {input_file}...")
            
            # Use pandas to read the CSV efficiently
            df = pd.read_csv(input_file, low_memory=False)
            total_records = len(df)
            
            print(f"Dataset loaded: {total_records:,} records")
            
            # Check if required date columns exist
            required_cols = ['Object Begin Date', 'Object End Date']
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                return OperationResult(
                    success=False, 
                    error=f"Required columns not found: {missing_cols}"
                )
            
            print(f"Creating year groups of {group_size} years each...")
            
            # Process date data and create year groups
            year_groups = self._create_year_groups(df, group_size)
            
            if not year_groups:
                return OperationResult(
                    success=False,
                    error="No valid date records found to create year groups"
                )
            
            # Save each year group
            files_created = []
            total_objects_placed = 0
            
            for year_range, group_df in year_groups.items():
                if len(group_df) == 0:
                    continue
                    
                filename = f"years_{year_range[0]:04d}_{year_range[1]:04d}.csv"
                filepath = os.path.join(output_dir, filename)
                
                # Write year group to CSV
                group_df.to_csv(filepath, index=False)
                files_created.append(filename)
                total_objects_placed += len(group_df)
                
                print(f"  {year_range[0]}-{year_range[1]}: {len(group_df):,} objects -> {filename}")
            
            # Calculate statistics
            records_with_dates = len(df.dropna(subset=['Object Begin Date', 'Object End Date']))
            avg_objects_per_group = total_objects_placed // len(files_created) if files_created else 0
            
            message = f"Successfully created {len(files_created)} year group files"
            message += f"\nTotal object-group placements: {total_objects_placed:,} (objects can appear in multiple groups)"
            message += f"\nRecords with valid dates: {records_with_dates:,} of {total_records:,}"
            message += f"\nYear groups written to: {output_dir}"
            message += f"\nAverage objects per group: {avg_objects_per_group:,}"
            
            return OperationResult(success=True, message=message)
            
        except Exception as e:
            return OperationResult(success=False, error=f"Failed to chunk data by year: {str(e)}")
    
    def _create_year_groups(self, df: pd.DataFrame, group_size: int) -> Dict[Tuple[int, int], pd.DataFrame]:
        """Create year groups with overlap support."""
        year_groups = {}
        
        # Convert date columns to numeric, coercing errors to NaN
        df['Object Begin Date'] = pd.to_numeric(df['Object Begin Date'], errors='coerce')
        df['Object End Date'] = pd.to_numeric(df['Object End Date'], errors='coerce')
        
        # Filter out records without valid date information
        valid_dates = df.dropna(subset=['Object Begin Date', 'Object End Date'])
        
        if len(valid_dates) == 0:
            return year_groups
        
        # Apply reasonable date bounds (5000 BCE to current year + 10)
        reasonable_min = -5000
        reasonable_max = 2030
        
        # Filter to reasonable date ranges
        reasonable_dates = valid_dates[
            (valid_dates['Object Begin Date'] >= reasonable_min) &
            (valid_dates['Object Begin Date'] <= reasonable_max) &
            (valid_dates['Object End Date'] >= reasonable_min) &
            (valid_dates['Object End Date'] <= reasonable_max)
        ]
        
        if len(reasonable_dates) == 0:
            print("Warning: No objects found within reasonable date range (-5000 to 2030)")
            return year_groups
        
        # Find the overall date range
        min_year = int(reasonable_dates['Object Begin Date'].min())
        max_year = int(reasonable_dates['Object End Date'].max())
        
        # Create year ranges
        year_ranges = []
        current_start = (min_year // group_size) * group_size
        
        while current_start <= max_year:
            current_end = current_start + group_size - 1
            year_ranges.append((current_start, current_end))
            current_start += group_size
        
        print(f"Processing {len(year_ranges)} year groups from {min_year} to {max_year}")
        print(f"Using {len(reasonable_dates):,} objects with reasonable dates (filtered from {len(valid_dates):,} total)")
        
        # Assign objects to year groups (with overlap)
        for year_range in year_ranges:
            range_start, range_end = year_range
            
            # Find objects that overlap with this year range
            overlapping_objects = reasonable_dates[
                (reasonable_dates['Object Begin Date'] <= range_end) &
                (reasonable_dates['Object End Date'] >= range_start)
            ].copy()
            
            year_groups[year_range] = overlapping_objects
        
        return year_groups
    
    def get_help(self) -> str:
        """Get help text for year chunking."""
        return """
Year Chunker - Split dataset by year ranges with overlap support

Usage: met-cli chunk year [options]

Optional arguments:
  --size <number>       Size of year groups in years (default: 100)
  --input <file>        Input CSV file (default: data/MetObjects.csv)
  --output <directory>  Output directory (default: chunks/years/)

Description:
  Splits the dataset into year range groups based on Object Begin Date and 
  Object End Date. Objects can appear in multiple groups if their date range
  spans multiple periods. Objects with ranges longer than a century will
  belong to all relevant groups.

Examples:
  met-cli chunk year --size 50                 # Create 50-year groups
  met-cli chunk year --size 100 --output centuries/  # Century groups
"""