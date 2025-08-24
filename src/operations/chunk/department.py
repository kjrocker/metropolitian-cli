"""
Department Chunker Operation

Splits datasets by museum department. Each artwork belongs to exactly one department,
creating separate files for each department found in the dataset.
"""

import os
import pandas as pd
from typing import Dict, Any
from ..base import BaseOperation, OperationResult


class DepartmentChunker(BaseOperation):
    """Split dataset by museum department."""
    
    def validate_args(self, args: Dict[str, Any]) -> bool:
        """Validate arguments for department chunking."""
        # Handle help request
        if 'help' in args:
            print(self.get_help())
            return False
        
        # Set default input file if not provided
        if 'input' not in args:
            args['input'] = 'data/MetObjects.csv'
        
        # Set default output directory if not provided
        if 'output' not in args:
            args['output'] = 'chunks/departments/'
        
        # Check if input file exists
        if not os.path.exists(args['input']):
            print(f"Error: Input file '{args['input']}' does not exist")
            return False
        
        return True
    
    def execute(self, args: Dict[str, Any]) -> OperationResult:
        """Execute department-based chunking using pandas for efficiency."""
        input_file = args['input']
        output_dir = args['output']
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            print(f"Loading dataset from {input_file}...")
            
            # Use pandas to read the CSV efficiently
            df = pd.read_csv(input_file, low_memory=False)
            total_records = len(df)
            
            print(f"Dataset loaded: {total_records:,} records")
            
            # Check if Department column exists
            if 'Department' not in df.columns:
                return OperationResult(
                    success=False, 
                    error="'Department' column not found in dataset"
                )
            
            # Get unique departments and their counts
            dept_counts = df['Department'].value_counts().sort_index()
            unique_departments = len(dept_counts)
            
            print(f"Found {unique_departments} departments:")
            for dept, count in dept_counts.items():
                print(f"  {dept}: {count:,} records")
            
            print(f"\nCreating department-specific files...")
            
            # Group by department and save each group
            files_created = []
            for dept_name, dept_df in df.groupby('Department'):
                # Clean department name for filename (remove special characters)
                safe_dept_name = self._sanitize_filename(dept_name)
                filename = f"{safe_dept_name}.csv"
                filepath = os.path.join(output_dir, filename)
                
                # Write department data to CSV
                dept_df.to_csv(filepath, index=False)
                files_created.append(filename)
                
                print(f"  {dept_name}: {len(dept_df):,} records -> {filename}")
            
            message = f"Successfully created {len(files_created)} department files from {total_records:,} records"
            message += f"\nDepartment files written to: {output_dir}"
            message += f"\nDepartments processed: {unique_departments}"
            
            return OperationResult(success=True, message=message)
            
        except Exception as e:
            return OperationResult(success=False, error=f"Failed to chunk data by department: {str(e)}")
    
    def _sanitize_filename(self, dept_name: str) -> str:
        """Convert department name to safe filename."""
        if pd.isna(dept_name) or dept_name == '':
            return 'unknown_department'
        
        # Replace spaces and special characters with underscores
        import re
        safe_name = re.sub(r'[^\w\-_\.]', '_', str(dept_name))
        safe_name = re.sub(r'_+', '_', safe_name)  # Replace multiple underscores with single
        safe_name = safe_name.strip('_').lower()  # Remove leading/trailing underscores and lowercase
        
        return safe_name if safe_name else 'unnamed_department'
    
    def get_help(self) -> str:
        """Get help text for department chunking."""
        return """
Department Chunker - Split dataset by museum department

Usage: met-cli chunk department [options]

Optional arguments:
  --input <file>        Input CSV file (default: data/MetObjects.csv)
  --output <directory>  Output directory (default: departments/)

Description:
  Splits the dataset into separate files for each museum department.
  Each artwork belongs to exactly one department, creating one CSV file
  per department with all artworks from that department.

Example:
  met-cli chunk department --output dept_files/
"""