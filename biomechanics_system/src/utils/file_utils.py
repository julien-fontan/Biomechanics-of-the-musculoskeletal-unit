"""
File utilities for the biomechanics system
"""

import os
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any
import json


class FileUtils:
    """
    Utility class for file operations
    """
    
    @staticmethod
    def create_or_modify_file(filename: str, new_value: str) -> None:
        """
        Create a new file or modify the first term before comma in existing file
        
        Args:
            filename: Name of the file to create or modify
            new_value: New value to write or replace
        """
        try:
            # Check if file exists
            try:
                with open(filename, 'r', encoding='utf-8') as file:
                    content = file.read().strip()
            except FileNotFoundError:
                content = None
            
            # If file doesn't exist, write new value
            if content is None:
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write(new_value)
                print(f"File '{filename}' created with value '{new_value}'.")
            else:
                # If file exists, modify the term before the first comma
                terms = content.split(',', 1)
                if len(terms) > 1:
                    terms[0] = new_value
                    new_content = ','.join(terms)
                else:
                    # Case where there's no comma in existing file
                    new_content = new_value
                
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write(new_content)
                print(f"File '{filename}' modified: {new_content}")
        
        except Exception as e:
            print(f"An error occurred: {e}")
    
    @staticmethod
    def ensure_directory_exists(directory_path: str) -> None:
        """
        Ensure that a directory exists, create if it doesn't
        
        Args:
            directory_path: Path to the directory
        """
        Path(directory_path).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def copy_file(source: str, destination: str, create_dirs: bool = True) -> bool:
        """
        Copy a file from source to destination
        
        Args:
            source: Source file path
            destination: Destination file path
            create_dirs: Whether to create destination directories
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if create_dirs:
                FileUtils.ensure_directory_exists(str(Path(destination).parent))
            
            shutil.copy2(source, destination)
            return True
        except Exception as e:
            print(f"Error copying file from {source} to {destination}: {e}")
            return False
    
    @staticmethod
    def move_file(source: str, destination: str, create_dirs: bool = True) -> bool:
        """
        Move a file from source to destination
        
        Args:
            source: Source file path
            destination: Destination file path
            create_dirs: Whether to create destination directories
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if create_dirs:
                FileUtils.ensure_directory_exists(str(Path(destination).parent))
            
            shutil.move(source, destination)
            return True
        except Exception as e:
            print(f"Error moving file from {source} to {destination}: {e}")
            return False
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """
        Delete a file
        
        Args:
            file_path: Path to the file to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            else:
                print(f"File not found: {file_path}")
                return False
        except Exception as e:
            print(f"Error deleting file {file_path}: {e}")
            return False
    
    @staticmethod
    def list_files_with_extension(directory: str, extension: str, 
                                 recursive: bool = False) -> List[str]:
        """
        List all files with a specific extension in a directory
        
        Args:
            directory: Directory to search
            extension: File extension (e.g., '.npy', '.py')
            recursive: Whether to search recursively
            
        Returns:
            List of file paths
        """
        files = []
        
        if not os.path.exists(directory):
            return files
        
        if recursive:
            for root, _, filenames in os.walk(directory):
                for filename in filenames:
                    if filename.endswith(extension):
                        files.append(os.path.join(root, filename))
        else:
            for filename in os.listdir(directory):
                if filename.endswith(extension) and os.path.isfile(os.path.join(directory, filename)):
                    files.append(os.path.join(directory, filename))
        
        return sorted(files)
    
    @staticmethod
    def get_file_size(file_path: str) -> Optional[int]:
        """
        Get file size in bytes
        
        Args:
            file_path: Path to the file
            
        Returns:
            File size in bytes, None if file doesn't exist
        """
        try:
            return os.path.getsize(file_path) if os.path.exists(file_path) else None
        except Exception:
            return None
    
    @staticmethod
    def get_directory_size(directory: str) -> int:
        """
        Get total size of all files in a directory
        
        Args:
            directory: Directory path
            
        Returns:
            Total size in bytes
        """
        total_size = 0
        
        if not os.path.exists(directory):
            return 0
        
        for root, _, filenames in os.walk(directory):
            for filename in filenames:
                file_path = os.path.join(root, filename)
                try:
                    total_size += os.path.getsize(file_path)
                except (OSError, FileNotFoundError):
                    pass
        
        return total_size
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """
        Format file size in human-readable format
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string
        """
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f} {size_names[i]}"
    
    @staticmethod
    def clean_filename(filename: str) -> str:
        """
        Clean filename by removing or replacing invalid characters
        
        Args:
            filename: Original filename
            
        Returns:
            Cleaned filename
        """
        # Characters not allowed in Windows filenames
        invalid_chars = '<>:"/\\|?*'
        
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Remove leading/trailing spaces and dots
        filename = filename.strip(' .')
        
        return filename
    
    @staticmethod
    def backup_file(file_path: str, backup_suffix: str = '.backup') -> bool:
        """
        Create a backup copy of a file
        
        Args:
            file_path: Path to the original file
            backup_suffix: Suffix to add to backup filename
            
        Returns:
            True if successful, False otherwise
        """
        if not os.path.exists(file_path):
            return False
        
        backup_path = file_path + backup_suffix
        return FileUtils.copy_file(file_path, backup_path)
    
    @staticmethod
    def create_project_structure(base_path: str, structure: Dict[str, Any]) -> bool:
        """
        Create a project directory structure
        
        Args:
            base_path: Base directory path
            structure: Dictionary defining the structure
            
        Returns:
            True if successful, False otherwise
        """
        try:
            FileUtils.ensure_directory_exists(base_path)
            
            for item_name, item_value in structure.items():
                item_path = os.path.join(base_path, item_name)
                
                if isinstance(item_value, dict):
                    # It's a directory with subdirectories
                    FileUtils.create_project_structure(item_path, item_value)
                elif item_value is None:
                    # It's a directory
                    FileUtils.ensure_directory_exists(item_path)
                else:
                    # It's a file with content
                    FileUtils.ensure_directory_exists(str(Path(item_path).parent))
                    with open(item_path, 'w', encoding='utf-8') as f:
                        f.write(item_value)
            
            return True
        except Exception as e:
            print(f"Error creating project structure: {e}")
            return False
    
    @staticmethod
    def save_json(data: Dict[str, Any], file_path: str, indent: int = 2) -> bool:
        """
        Save data as JSON file
        
        Args:
            data: Data to save
            file_path: Path to save the file
            indent: JSON indentation
            
        Returns:
            True if successful, False otherwise
        """
        try:
            FileUtils.ensure_directory_exists(str(Path(file_path).parent))
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=indent, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving JSON file {file_path}: {e}")
            return False
    
    @staticmethod
    def load_json(file_path: str) -> Optional[Dict[str, Any]]:
        """
        Load data from JSON file
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            Loaded data or None if error
        """
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                print(f"JSON file not found: {file_path}")
                return None
        except Exception as e:
            print(f"Error loading JSON file {file_path}: {e}")
            return None