"""
Size Chunker Operation

Splits large datasets into manageable pieces by number of records.
Uses pandas for efficient handling of large CSV files.
"""

import os
import pandas as pd
from typing import Dict, Any
from ..base import BaseOperation, OperationResult


class SizeChunker(BaseOperation):
    """Split dataset by number of records per chunk."""
    
    def validate_args(self, args: Dict[str, Any]) -> bool:
        """Validate arguments for size chunking."""
        # Handle help request
        if 'help' in args:
            print(self.get_help())
            return False
        
        required = ['records']
        if not self._validate_required_args(args, required):
            print(self.get_help())
            return False
        
        try:
            records = int(args['records'])
            if records <= 0:
                print("Error: Number of records must be positive")
                return False
        except ValueError:
            print("Error: Records must be a valid integer")
            return False
        
        # Set default input file if not provided
        if 'input' not in args:
            args['input'] = 'data/MetObjects.csv'
        
        # Set default output directory if not provided
        if 'output' not in args:
            args['output'] = 'chunks/'
        
        # Check if input file exists
        if not os.path.exists(args['input']):
            print(f"Error: Input file '{args['input']}' does not exist")
            return False
        
        return True
    
    def execute(self, args: Dict[str, Any]) -> OperationResult:
        """Execute size-based chunking using pandas for efficiency."""
        input_file = args['input']
        output_dir = args['output']
        chunk_size = int(args['records'])
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            print(f"Loading dataset from {input_file}...")
            
            # Use pandas to read the CSV efficiently
            df = pd.read_csv(input_file, low_memory=False)
            total_records = len(df)
            
            print(f"Dataset loaded: {total_records:,} records")
            print(f"Creating chunks of {chunk_size:,} records each...")
            
            # Calculate number of chunks
            num_chunks = (total_records + chunk_size - 1) // chunk_size
            
            # Split dataframe into chunks and save
            for chunk_num in range(num_chunks):
                start_idx = chunk_num * chunk_size
                end_idx = min((chunk_num + 1) * chunk_size, total_records)
                
                chunk_df = df.iloc[start_idx:end_idx]
                
                filename = f"chunk_{chunk_num:04d}.csv"
                filepath = os.path.join(output_dir, filename)
                
                # Write chunk to CSV
                chunk_df.to_csv(filepath, index=False)
                
                print(f"  Chunk {chunk_num + 1}/{num_chunks}: {len(chunk_df):,} records -> {filename}")
            
            message = f"Successfully created {num_chunks} chunks from {total_records:,} records"
            message += f"\nChunks written to: {output_dir}"
            message += f"\nAverage chunk size: {total_records // num_chunks:,} records"
            
            return OperationResult(success=True, message=message)
            
        except Exception as e:
            return OperationResult(success=False, error=f"Failed to chunk data: {str(e)}")
    
    def get_help(self) -> str:
        """Get help text for size chunking."""
        return """
Size Chunker - Split dataset by number of records

Usage: met-cli chunk size --records <number> [options]

Required arguments:
  --records <number>    Number of records per chunk

Optional arguments:
  --input <file>        Input CSV file (default: data/MetObjects.csv)
  --output <directory>  Output directory (default: chunks/)

Example:
  met-cli chunk size --records 1000 --output my_chunks/
"""