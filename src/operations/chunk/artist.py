"""
Artist Chunker Operation

Splits datasets by artist using Constituent ID for identification and Artist Alpha Sort 
for filename generation. Each artwork can belong to one or more artists, creating 
separate files for each unique artist found in the dataset.
"""

import os
import pandas as pd
from typing import Dict, Any
from ..base import BaseOperation, OperationResult


class ArtistChunker(BaseOperation):
    """Split dataset by artist using Constituent ID and Artist Alpha Sort fields."""
    
    def validate_args(self, args: Dict[str, Any]) -> bool:
        """Validate arguments for artist chunking."""
        # Handle help request
        if 'help' in args:
            print(self.get_help())
            return False
        
        # Set default input file if not provided
        if 'input' not in args:
            args['input'] = 'data/MetObjects.csv'
        
        # Set default output directory if not provided
        if 'output' not in args:
            args['output'] = 'chunks/artists/'
        
        # Check if input file exists
        if not os.path.exists(args['input']):
            print(f"Error: Input file '{args['input']}' does not exist")
            return False
        
        return True
    
    def execute(self, args: Dict[str, Any]) -> OperationResult:
        """Execute artist-based chunking using pandas for efficiency."""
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
            
            # Check if required columns exist
            required_columns = ['Constituent ID', 'Artist Alpha Sort']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                return OperationResult(
                    success=False,
                    error=f"Required columns not found in dataset: {', '.join(missing_columns)}"
                )
            
            # Filter out records without artist information
            artist_df = df.dropna(subset=['Constituent ID', 'Artist Alpha Sort'])
            records_with_artists = len(artist_df)
            
            if records_with_artists == 0:
                return OperationResult(
                    success=False,
                    error="No records found with artist information (Constituent ID and Artist Alpha Sort)"
                )
            
            print(f"Records with artist information: {records_with_artists:,}")
            
            # Separate single artists from multiple artist records
            single_artist_records = []
            multiple_artist_records = []
            
            for _, row in artist_df.iterrows():
                artist_role = str(row['Artist Role'])
                # Check if this is a multiple artist case (contains pipes in constituent ID)
                if '|' in artist_role:
                    multiple_artist_records.append(row)
                else:
                    single_artist_records.append(row)
            
            single_artist_df = pd.DataFrame(single_artist_records) if single_artist_records else pd.DataFrame()
            multiple_artist_df = pd.DataFrame(multiple_artist_records) if multiple_artist_records else pd.DataFrame()
            
            print(f"Records with single artists: {len(single_artist_df):,}")
            print(f"Records with multiple artists: {len(multiple_artist_df):,}")
            
            files_created = []
            
            # Handle multiple artist records first
            if len(multiple_artist_df) > 0:
                filename = "0000_multiple_artists.csv"
                filepath = os.path.join(output_dir, filename)
                multiple_artist_df.to_csv(filepath, index=False)
                files_created.append(filename)
                print(f"  Multiple artists: {len(multiple_artist_df):,} records -> {filename}")
            
            # Handle single artist records
            if len(single_artist_df) > 0:
                artist_groups = single_artist_df.groupby('Constituent ID')
                unique_artists = len(artist_groups)
                
                print(f"Found {unique_artists:,} unique single artists")
                print(f"\nCreating artist-specific files...")
                
                # Process each unique artist
                for constituent_id, artist_group in artist_groups:
                    # Get the Artist Alpha Sort for filename (use first occurrence)
                    artist_alpha_sort = artist_group['Artist Alpha Sort'].iloc[0]
                    
                    # Create filename with constituent ID prefix and truncated artist name
                    truncated_name = str(artist_alpha_sort)[:20] if pd.notna(artist_alpha_sort) else "unknown"
                    safe_artist_name = self._sanitize_filename(truncated_name)
                    filename = f"{constituent_id}_{safe_artist_name}.csv"
                    filepath = os.path.join(output_dir, filename)
                    
                    # Write artist data to CSV
                    artist_group.to_csv(filepath, index=False)
                    files_created.append(filename)
                    
                    # Get display name for logging (fallback to alpha sort if no display name)
                    display_name = artist_group['Artist Display Name'].iloc[0] if 'Artist Display Name' in artist_group.columns else artist_alpha_sort
                    print(f"  {display_name}: {len(artist_group):,} records -> {filename}")
            
            # Update final statistics
            unique_single_artists = len(single_artist_df.groupby('Constituent ID')) if len(single_artist_df) > 0 else 0
            multiple_artist_files = 1 if len(multiple_artist_df) > 0 else 0
            
            message = f"Successfully created {len(files_created):,} artist files from {records_with_artists:,} records"
            message += f"\nArtist files written to: {output_dir}"
            message += f"\nSingle artist files: {unique_single_artists:,}"
            message += f"\nMultiple artist files: {multiple_artist_files}"
            message += f"\nRecords without artist info skipped: {total_records - records_with_artists:,}"
            
            return OperationResult(success=True, message=message)
            
        except Exception as e:
            return OperationResult(success=False, error=f"Failed to chunk data by artist: {str(e)}")
    
    def _sanitize_filename(self, artist_name: str) -> str:
        """Convert artist name to safe filename."""
        if pd.isna(artist_name) or artist_name == '':
            return 'unknown_artist'
        
        # Replace spaces and special characters with underscores
        import re
        safe_name = re.sub(r'[^\w\-_\.]', '_', str(artist_name))
        safe_name = re.sub(r'_+', '_', safe_name)  # Replace multiple underscores with single
        safe_name = safe_name.strip('_').lower()  # Remove leading/trailing underscores and lowercase
        
        return safe_name if safe_name else 'unnamed_artist'
    
    def get_help(self) -> str:
        """Get help text for artist chunking."""
        return """
Artist Chunker - Split dataset by artist

Usage: met-cli chunk artist [options]

Optional arguments:
  --input <file>        Input CSV file (default: data/MetObjects.csv)
  --output <directory>  Output directory (default: chunks/artists/)

Description:
  Splits the dataset into separate files for each unique artist based on
  Constituent ID. Uses Artist Alpha Sort field for filename generation.
  Records without artist information (missing Constituent ID or Artist Alpha Sort)
  are excluded from the output.

Example:
  met-cli chunk artist --output artist_files/
"""