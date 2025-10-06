"""
Data loading utilities
"""

import numpy as np
from typing import Optional, Tuple, Union
from pathlib import Path
import os


class DataLoader:
    """
    Handles loading and preprocessing of motion capture data
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize data loader
        
        Args:
            config: Configuration dictionary for data loading
        """
        self.config = config or {}
        self.default_path = self.config.get('default_path', '')
        self.sampling_rate = self.config.get('sampling_rate', 80.0)
        self.start_frame = self.config.get('start_frame', 0)
        self.file_extension = self.config.get('file_extension', '.npy')
    
    def load_positions(self, file_path: str, start_frame: Optional[int] = None,
                      end_frame: Optional[int] = None) -> np.ndarray:
        """
        Load position data from file
        
        Args:
            file_path: Path to the position data file
            start_frame: Starting frame index (None to use config default)
            end_frame: Ending frame index (None for all frames)
            
        Returns:
            Position data array of shape (n_joints, n_frames, 2)
        """
        start_frame = start_frame if start_frame is not None else self.start_frame
        
        # Handle different file path formats
        full_path = self._resolve_file_path(file_path)
        
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Position data file not found: {full_path}")
        
        # Load data based on file extension
        if full_path.endswith('.npy'):
            positions = np.load(full_path)
        else:
            raise ValueError(f"Unsupported file format: {Path(full_path).suffix}")
        
        # Apply frame selection
        if end_frame is None:
            positions = positions[:, start_frame:, :]
        else:
            positions = positions[:, start_frame:end_frame, :]
        
        print(f"Loaded position data: {positions.shape}")
        return positions
    
    def load_angles(self, file_path: str, start_frame: Optional[int] = None,
                   end_frame: Optional[int] = None) -> np.ndarray:
        """
        Load angle data from file
        
        Args:
            file_path: Path to the angle data file
            start_frame: Starting frame index
            end_frame: Ending frame index
            
        Returns:
            Angle data array
        """
        start_frame = start_frame if start_frame is not None else self.start_frame
        
        full_path = self._resolve_file_path(file_path)
        
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Angle data file not found: {full_path}")
        
        if full_path.endswith('.npy'):
            angles = np.load(full_path)
        else:
            raise ValueError(f"Unsupported file format: {Path(full_path).suffix}")
        
        # Apply frame selection
        if end_frame is None:
            angles = angles[:, start_frame:]
        else:
            angles = angles[:, start_frame:end_frame]
        
        return angles
    
    def save_positions(self, positions: np.ndarray, file_path: str) -> None:
        """
        Save position data to file
        
        Args:
            positions: Position data array
            file_path: Path to save the file
        """
        full_path = self._resolve_file_path(file_path)
        
        # Create directory if it doesn't exist
        Path(full_path).parent.mkdir(parents=True, exist_ok=True)
        
        if full_path.endswith('.npy'):
            np.save(full_path, positions)
        else:
            raise ValueError(f"Unsupported file format for saving: {Path(full_path).suffix}")
        
        print(f"Saved position data to: {full_path}")
    
    def save_angles(self, angles: np.ndarray, file_path: str) -> None:
        """
        Save angle data to file
        
        Args:
            angles: Angle data array
            file_path: Path to save the file
        """
        full_path = self._resolve_file_path(file_path)
        
        # Create directory if it doesn't exist
        Path(full_path).parent.mkdir(parents=True, exist_ok=True)
        
        if full_path.endswith('.npy'):
            np.save(full_path, angles)
        else:
            raise ValueError(f"Unsupported file format for saving: {Path(full_path).suffix}")
        
        print(f"Saved angle data to: {full_path}")
    
    def _resolve_file_path(self, file_path: str) -> str:
        """
        Resolve file path, handling relative paths and default extensions
        
        Args:
            file_path: Input file path
            
        Returns:
            Resolved absolute file path
        """
        # If it's already an absolute path, use it
        if os.path.isabs(file_path):
            return file_path
        
        # Check if it's a simple filename or number
        if file_path.isdigit() or (not os.sep in file_path and not '.' in file_path):
            # It's probably a file number/id, construct full path
            base_name = f"{file_path}_pos"
            full_path = os.path.join(self.default_path, base_name + self.file_extension)
        else:
            # It's a relative path
            if not file_path.endswith(self.file_extension):
                file_path += self.file_extension
            full_path = os.path.join(self.default_path, file_path)
        
        return full_path
    
    def list_available_files(self, directory: Optional[str] = None) -> list:
        """
        List available data files in the specified directory
        
        Args:
            directory: Directory to search (None for default path)
            
        Returns:
            List of available data files
        """
        search_dir = directory or self.default_path
        
        if not os.path.exists(search_dir):
            print(f"Directory not found: {search_dir}")
            return []
        
        files = []
        for file in os.listdir(search_dir):
            if file.endswith(self.file_extension):
                files.append(file)
        
        return sorted(files)
    
    def get_file_info(self, file_path: str) -> dict:
        """
        Get information about a data file
        
        Args:
            file_path: Path to the data file
            
        Returns:
            Dictionary containing file information
        """
        full_path = self._resolve_file_path(file_path)
        
        if not os.path.exists(full_path):
            return {'error': f'File not found: {full_path}'}
        
        try:
            data = np.load(full_path)
            
            info = {
                'file_path': full_path,
                'file_size': os.path.getsize(full_path),
                'data_shape': data.shape,
                'data_type': str(data.dtype),
                'file_exists': True
            }
            
            if data.ndim >= 2:
                info['num_joints'] = data.shape[0]
                info['num_frames'] = data.shape[1]
                if data.ndim == 3:
                    info['dimensions'] = data.shape[2]
            
            return info
            
        except Exception as e:
            return {'error': f'Error reading file: {str(e)}'}
    
    def validate_data_format(self, data: np.ndarray, expected_dims: int = 3) -> Tuple[bool, str]:
        """
        Validate data format
        
        Args:
            data: Data array to validate
            expected_dims: Expected number of dimensions
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(data, np.ndarray):
            return False, "Data must be a numpy array"
        
        if data.ndim != expected_dims:
            return False, f"Expected {expected_dims} dimensions, got {data.ndim}"
        
        if expected_dims == 3:
            # For position data: (n_joints, n_frames, 2)
            if data.shape[2] != 2:
                return False, "Position data must have 2 coordinates (x, y)"
        
        if np.any(np.isnan(data)):
            return False, "Data contains NaN values"
        
        if np.any(np.isinf(data)):
            return False, "Data contains infinite values"
        
        return True, "Data format is valid"
    
    def preprocess_data(self, data: np.ndarray, remove_outliers: bool = True,
                       fill_missing: bool = True) -> np.ndarray:
        """
        Preprocess data by removing outliers and filling missing values
        
        Args:
            data: Input data array
            remove_outliers: Whether to remove outliers
            fill_missing: Whether to fill missing values
            
        Returns:
            Preprocessed data array
        """
        processed_data = data.copy()
        
        if remove_outliers:
            # Simple outlier removal using z-score
            for i in range(data.shape[0]):  # For each joint
                for j in range(data.shape[2]) if data.ndim == 3 else [0]:  # For each coordinate
                    if data.ndim == 3:
                        values = data[i, :, j]
                    else:
                        values = data[i, :]
                    
                    z_scores = np.abs((values - np.mean(values)) / np.std(values))
                    outlier_mask = z_scores > 3  # 3 standard deviations
                    
                    if data.ndim == 3:
                        processed_data[i, outlier_mask, j] = np.nan
                    else:
                        processed_data[i, outlier_mask] = np.nan
        
        if fill_missing:
            # Fill NaN values with linear interpolation
            for i in range(processed_data.shape[0]):
                if processed_data.ndim == 3:
                    for j in range(processed_data.shape[2]):
                        values = processed_data[i, :, j]
                        nan_mask = np.isnan(values)
                        if np.any(nan_mask):
                            valid_indices = np.where(~nan_mask)[0]
                            if len(valid_indices) > 1:
                                processed_data[i, nan_mask, j] = np.interp(
                                    np.where(nan_mask)[0],
                                    valid_indices,
                                    values[valid_indices]
                                )
                else:
                    values = processed_data[i, :]
                    nan_mask = np.isnan(values)
                    if np.any(nan_mask):
                        valid_indices = np.where(~nan_mask)[0]
                        if len(valid_indices) > 1:
                            processed_data[i, nan_mask] = np.interp(
                                np.where(nan_mask)[0],
                                valid_indices,
                                values[valid_indices]
                            )
        
        return processed_data