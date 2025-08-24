"""
CLI Framework for Metropolitan Museum CLI Tool

Provides command registration, routing, argument parsing, validation,
help generation, error handling, and plugin discovery for operations.
"""

import click
from typing import Dict, List, Type
from .config import Config
from ..operations.base import BaseOperation


class CliManager:
    """Main CLI manager handling command registration and execution."""
    
    def __init__(self):
        self.operations: Dict[str, Type[BaseOperation]] = {}
        self.config = Config()
        self._register_operations()
    
    def _register_operations(self):
        """Register all available operations."""
        from ..operations.chunk.size import SizeChunker
        from ..operations.chunk.department import DepartmentChunker
        from ..operations.chunk.artist import ArtistChunker
        from ..operations.chunk.year import YearChunker
        from ..operations.query.unique import UniqueQuery
        
        self.register_operation("chunk", "size", SizeChunker)
        self.register_operation("chunk", "department", DepartmentChunker)
        self.register_operation("chunk", "artist", ArtistChunker)
        self.register_operation("chunk", "year", YearChunker)
        self.register_operation("query", "unique", UniqueQuery)
    
    def register_operation(self, category: str, name: str, operation_class: Type[BaseOperation]):
        """Register an operation class for CLI access."""
        key = f"{category}:{name}"
        self.operations[key] = operation_class
    
    def run(self, args: List[str]) -> int:
        """Run the CLI with given arguments."""
        if not args:
            self._show_help()
            return 0
            
        # Handle category-level help (e.g., "chunk" or "chunk --help")
        if len(args) == 1 or (len(args) == 2 and args[1] == '--help'):
            category = args[0]
            self._show_category_help(category)
            return 0
            
        if len(args) < 2:
            print("Error: Please specify both category and operation")
            self._show_help()
            return 1
            
        category = args[0]
        operation = args[1]
        key = f"{category}:{operation}"
        
        if key not in self.operations:
            print(f"Error: Unknown operation '{category} {operation}'")
            self._show_available_operations()
            return 1
        
        operation_class = self.operations[key]
        operation_instance = operation_class(self.config)
        
        # Parse remaining arguments
        operation_args = args[2:]
        parsed_args = self._parse_args(operation_args)
        
        # Handle operation-level help
        if 'help' in parsed_args:
            print(operation_instance.get_help())
            return 0
        
        try:
            if not operation_instance.validate_args(parsed_args):
                return 1
            
            result = operation_instance.execute(parsed_args)
            if result.success:
                if result.message:
                    print(result.message)
                return 0
            else:
                print(f"Error: {result.error}")
                return 1
                
        except Exception as e:
            print(f"Error executing operation: {e}")
            return 1
    
    def _parse_args(self, args: List[str]) -> Dict[str, any]:
        """Parse command line arguments into a dictionary."""
        parsed = {}
        i = 0
        while i < len(args):
            if args[i].startswith('--'):
                key = args[i][2:]
                if i + 1 < len(args) and not args[i + 1].startswith('--'):
                    parsed[key] = args[i + 1]
                    i += 2
                else:
                    parsed[key] = True
                    i += 1
            else:
                # Positional argument
                if 'input' not in parsed:
                    parsed['input'] = args[i]
                i += 1
        return parsed
    
    def _show_help(self):
        """Show general help information."""
        print("Metropolitan Museum CLI Tool")
        print("\nUsage: met-cli <category> <operation> [options]")
        print("\nAvailable operations:")
        self._show_available_operations()
    
    def _show_available_operations(self):
        """Show all available operations."""
        for key in sorted(self.operations.keys()):
            category, operation = key.split(':')
            operation_class = self.operations[key]
            print(f"  {category} {operation} - {operation_class.__doc__ or 'No description'}")
    
    def _show_category_help(self, category: str):
        """Show help for a specific category."""
        category_ops = []
        for key in sorted(self.operations.keys()):
            cat, operation = key.split(':')
            if cat == category:
                operation_class = self.operations[key]
                category_ops.append((operation, operation_class))
        
        if not category_ops:
            print(f"Error: Unknown category '{category}'")
            self._show_available_operations()
            return
        
        print(f"Metropolitan Museum CLI Tool - {category.title()} Operations")
        print(f"\nUsage: met-cli {category} <operation> [options]")
        print(f"\nAvailable {category} operations:")
        
        for operation, operation_class in category_ops:
            print(f"  {operation} - {operation_class.__doc__ or 'No description'}")
        
        print(f"\nFor detailed help on a specific operation, use:")
        print(f"  met-cli {category} <operation> --help")
        
        if category == "chunk":
            print(f"\nChunk operations split the Metropolitan Museum dataset into smaller,")
            print(f"more manageable pieces based on different criteria such as size,")
            print(f"department, artist, or date ranges.")
        elif category == "query":
            print(f"\nQuery operations search, filter, and extract specific records from")
            print(f"the Metropolitan Museum dataset based on various criteria and conditions.")