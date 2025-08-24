"""
Unique Query Operation

Extracts unique records based on specified field(s) from the dataset.
Supports single or multiple fields for uniqueness determination and includes
blacklisting of inherently unique fields to prevent meaningless queries.
"""

import os
import pandas as pd
from typing import Dict, Any, List, Set
from ..base import BaseOperation, OperationResult


class UniqueQuery(BaseOperation):
    """Extract unique records based on specified field(s)."""
    
    # Fields that are inherently unique and should be blacklisted
    BLACKLISTED_FIELDS: Set[str] = {
        'Object ID',
        'Object Number',
        'Artist ULAN URL',
        'Artist Wikidata URL', 
        'Object Wikidata URL',
        'Link Resource',
        'Metadata Date'
    }
    
    def validate_args(self, args: Dict[str, Any]) -> bool:
        """Validate arguments for unique query."""
        # Handle help request
        if 'help' in args:
            print(self.get_help())
            return False
        
        # Check for required fields argument
        if 'fields' not in args:
            print("Error: Missing required argument --fields")
            print("Please specify one or more field names to check for uniqueness")
            print("\nExample: --fields Department")
            print("Example: --fields \"Department,Culture\"")
            return False
        
        # Parse and validate field names
        fields_str = str(args['fields'])
        field_list = [field.strip() for field in fields_str.split(',')]
        
        if not field_list or field_list == ['']:
            print("Error: No valid field names provided")
            return False
        
        # Check for blacklisted fields
        blacklisted_found = []
        for field in field_list:
            if field in self.BLACKLISTED_FIELDS:
                blacklisted_found.append(field)
        
        if blacklisted_found:
            print(f"Error: The following fields are blacklisted as they are inherently unique:")
            for field in blacklisted_found:
                print(f"  - {field}")
            print(f"\nBlacklisted fields: {', '.join(sorted(self.BLACKLISTED_FIELDS))}")
            print("Please choose different field(s) for uniqueness analysis.")
            return False
        
        # Store parsed fields for later use
        args['parsed_fields'] = field_list
        
        # Set default input file if not provided
        if 'input' not in args:
            args['input'] = 'data/MetObjects.csv'
        
        # Set default output file if not provided
        if 'output' not in args:
            safe_fields = '_'.join([field.replace(' ', '') for field in field_list])
            args['output'] = f'unique_{safe_fields}.csv'
        
        # Check if input file exists
        if not os.path.exists(args['input']):
            print(f"Error: Input file '{args['input']}' does not exist")
            return False
        
        return True
    
    def execute(self, args: Dict[str, Any]) -> OperationResult:
        """Execute unique record extraction."""
        input_file = args['input']
        output_file = args['output']
        field_list = args['parsed_fields']
        
        try:
            print(f"Loading dataset from {input_file}...")
            
            # Use pandas to read the CSV efficiently
            df = pd.read_csv(input_file, low_memory=False)
            total_records = len(df)
            
            print(f"Dataset loaded: {total_records:,} records")
            
            # Check if all specified fields exist in the dataset
            missing_fields = [field for field in field_list if field not in df.columns]
            if missing_fields:
                return OperationResult(
                    success=False,
                    error=f"The following field(s) were not found in the dataset: {', '.join(missing_fields)}"
                )
            
            print(f"Analyzing uniqueness based on field(s): {', '.join(field_list)}")
            
            # Drop rows where any of the specified fields are null/empty
            # This ensures we're only working with complete records for the analysis
            original_count = len(df)
            df_clean = df.dropna(subset=field_list)
            
            # Also remove records where specified fields are empty strings
            for field in field_list:
                df_clean = df_clean[df_clean[field].astype(str).str.strip() != '']
            
            records_with_complete_fields = len(df_clean)
            
            if records_with_complete_fields == 0:
                return OperationResult(
                    success=False,
                    error=f"No records found with complete data for the specified field(s): {', '.join(field_list)}"
                )
            
            print(f"Records with complete data for specified fields: {records_with_complete_fields:,}")
            
            # Get unique records based on the specified fields
            unique_df = df_clean.drop_duplicates(subset=field_list, keep='first')
            unique_count = len(unique_df)
            
            print(f"Unique combinations found: {unique_count:,}")
            
            if unique_count == records_with_complete_fields:
                print("Note: All records with complete field data are already unique")
            else:
                duplicates_removed = records_with_complete_fields - unique_count
                print(f"Duplicate records removed: {duplicates_removed:,}")
            
            # Create output directory if needed
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            
            # Save the unique records
            unique_df.to_csv(output_file, index=False)
            
            # Generate summary statistics
            summary_stats = self._generate_field_summary(unique_df, field_list)
            
            message = f"Successfully extracted {unique_count:,} unique records from {total_records:,} total records"
            message += f"\nBased on field(s): {', '.join(field_list)}"
            message += f"\nOutput written to: {output_file}"
            message += f"\nRecords with incomplete field data excluded: {original_count - records_with_complete_fields:,}"
            if summary_stats:
                message += f"\n\nField Summary:\n{summary_stats}"
            
            return OperationResult(success=True, message=message)
            
        except Exception as e:
            return OperationResult(success=False, error=f"Failed to extract unique records: {str(e)}")
    
    def _generate_field_summary(self, df: pd.DataFrame, field_list: List[str]) -> str:
        """Generate summary statistics for the unique fields."""
        summary_lines = []
        
        for field in field_list:
            if field in df.columns:
                unique_values = df[field].nunique()
                total_values = len(df[field].dropna())
                
                # Get top 5 most common values
                if total_values > 0:
                    top_values = df[field].value_counts().head(5)
                    summary_lines.append(f"  {field}:")
                    summary_lines.append(f"    Unique values: {unique_values:,}")
                    summary_lines.append(f"    Most common:")
                    
                    for value, count in top_values.items():
                        percentage = (count / total_values) * 100
                        summary_lines.append(f"      {value}: {count:,} ({percentage:.1f}%)")
        
        return '\n'.join(summary_lines) if summary_lines else ""
    
    def get_help(self) -> str:
        """Get help text for unique query."""
        blacklisted = ', '.join(sorted(self.BLACKLISTED_FIELDS))
        
        return f"""
Unique Query - Extract unique records based on specified field(s)

Usage: met-cli query unique --fields <field_name(s)> [options]

Required arguments:
  --fields <field_name(s)>  Field name(s) to determine uniqueness
                           Single field: --fields Department
                           Multiple fields: --fields "Department,Culture"

Optional arguments:
  --input <file>           Input CSV file (default: data/MetObjects.csv)
  --output <file>          Output CSV file (default: unique_<fields>.csv)

Description:
  Extracts records that are unique based on the specified field(s).
  For multiple fields, records are considered unique if the combination
  of all specified field values is unique. Records with missing data
  in the specified fields are excluded from the analysis.

Blacklisted Fields (inherently unique):
  {blacklisted}

Examples:
  # Find unique artworks by department
  met-cli query unique --fields Department
  
  # Find unique artist-culture combinations
  met-cli query unique --fields "Artist Display Name,Culture"
  
  # Find unique objects by classification and period
  met-cli query unique --fields "Classification,Period" --output unique_class_period.csv

Note:
  - First occurrence of each unique combination is kept
  - Records with empty/null values in specified fields are excluded
  - Summary statistics show the most common values for each field
"""