"""
Kinematics analysis module
"""

import numpy as np
from typing import Optional, Tuple
from scipy.interpolate import interp1d
from scipy.signal import butter, filtfilt


class KinematicsAnalyzer:
    """
    Handles all kinematic calculations including angles, velocities, and accelerations
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize the kinematics analyzer
        
        Args:
            config: Configuration dictionary for kinematics parameters
        """
        self.config = config or {}
        self.filter_cutoff = self.config.get('filter_cutoff', 6.0)  # Hz
        self.sampling_rate = self.config.get('sampling_rate', 80.0)  # Hz
        self.filter_order = self.config.get('filter_order', 5)
    
    def calculate_distance(self, point1: np.ndarray, point2: np.ndarray) -> float:
        """
        Calculate Euclidean distance between two points
        
        Args:
            point1: First point coordinates [x, y]
            point2: Second point coordinates [x, y]
            
        Returns:
            Distance between the points
        """
        return np.sqrt(np.sum((point1 - point2) ** 2))
    
    def calculate_angle(self, point1: np.ndarray, point2: np.ndarray, point3: np.ndarray) -> float:
        """
        Calculate oriented angle between three points
        
        Args:
            point1: First point coordinates [x, y]
            point2: Vertex point coordinates [x, y] 
            point3: Third point coordinates [x, y]
            
        Returns:
            Oriented angle in radians
        """
        # Calculate vectors from vertex to other points
        vector1 = point1 - point2
        vector2 = point3 - point2
        
        # Calculate angles using atan2 for proper orientation
        angle1 = np.arctan2(vector1[1], vector1[0])
        angle2 = np.arctan2(vector2[1], vector2[0])
        
        # Calculate oriented angle
        angle_diff = angle2 - angle1
        
        # Normalize to [-π, π]
        while angle_diff > np.pi:
            angle_diff -= 2 * np.pi
        while angle_diff < -np.pi:
            angle_diff += 2 * np.pi
            
        return angle_diff
    
    def calculate_joint_angles(self, positions: np.ndarray) -> np.ndarray:
        """
        Calculate joint angles from position data
        
        Args:
            positions: Position array of shape (n_joints, n_frames, 2)
            
        Returns:
            Joint angles array of shape (n_joints-2, n_frames)
        """
        n_joints, n_frames, _ = positions.shape
        angles = np.zeros((n_joints - 2, n_frames))
        
        # Calculate angles for each triplet of consecutive joints
        for frame in range(n_frames):
            for joint_idx in range(1, n_joints - 1):
                point1 = positions[joint_idx - 1, frame, :]
                point2 = positions[joint_idx, frame, :]
                point3 = positions[joint_idx + 1, frame, :]
                
                angles[joint_idx - 1, frame] = self.calculate_angle(point1, point2, point3)
        
        return angles
    
    def apply_lowpass_filter(self, data: np.ndarray, cutoff: Optional[float] = None, 
                           sampling_rate: Optional[float] = None) -> np.ndarray:
        """
        Apply Butterworth low-pass filter to data
        
        Args:
            data: Input data array
            cutoff: Cutoff frequency in Hz (default: self.filter_cutoff)
            sampling_rate: Sampling rate in Hz (default: self.sampling_rate)
            
        Returns:
            Filtered data
        """
        cutoff = cutoff or self.filter_cutoff
        sampling_rate = sampling_rate or self.sampling_rate
        
        nyquist = 0.5 * sampling_rate
        normal_cutoff = cutoff / nyquist
        
        b, a = butter(self.filter_order, normal_cutoff, btype='low', analog=False)
        
        # Handle multi-dimensional arrays
        if data.ndim == 1:
            return filtfilt(b, a, data)
        else:
            filtered_data = np.zeros_like(data)
            for i in range(data.shape[0]):
                if data.ndim == 2:
                    filtered_data[i, :] = filtfilt(b, a, data[i, :])
                elif data.ndim == 3:
                    for j in range(data.shape[2]):
                        filtered_data[i, :, j] = filtfilt(b, a, data[i, :, j])
            return filtered_data
    
    def calculate_velocities(self, positions: np.ndarray, filter_data: bool = True) -> np.ndarray:
        """
        Calculate velocities from position data using finite differences
        
        Args:
            positions: Position array of shape (n_joints, n_frames, 2)
            filter_data: Whether to apply low-pass filtering
            
        Returns:
            Velocity array of shape (n_joints, n_frames, 2)
        """
        # Calculate finite differences
        velocities = np.gradient(positions, axis=1) * self.sampling_rate
        
        if filter_data:
            velocities = self.apply_lowpass_filter(velocities)
        
        return velocities
    
    def calculate_accelerations(self, velocities: np.ndarray, filter_data: bool = True) -> np.ndarray:
        """
        Calculate accelerations from velocity data using finite differences
        
        Args:
            velocities: Velocity array of shape (n_joints, n_frames, 2)
            filter_data: Whether to apply low-pass filtering
            
        Returns:
            Acceleration array of shape (n_joints, n_frames, 2)
        """
        # Calculate finite differences
        accelerations = np.gradient(velocities, axis=1) * self.sampling_rate
        
        if filter_data:
            accelerations = self.apply_lowpass_filter(accelerations)
        
        return accelerations
    
    def interpolate_data(self, data: np.ndarray, target_frequency: float) -> np.ndarray:
        """
        Interpolate data to a target frequency
        
        Args:
            data: Input data array
            target_frequency: Target sampling frequency in Hz
            
        Returns:
            Interpolated data array
        """
        n_points = data.shape[1] if data.ndim > 1 else len(data)
        original_indices = np.arange(n_points)
        
        # Calculate new indices for target frequency
        frequency_ratio = target_frequency / self.sampling_rate
        n_points_new = int(n_points * frequency_ratio)
        new_indices = np.linspace(0, n_points - 1, n_points_new)
        
        if data.ndim == 1:
            interp_func = interp1d(original_indices, data, kind='linear')
            return interp_func(new_indices)
        else:
            interpolated_data = np.zeros((data.shape[0], n_points_new, *data.shape[2:]))
            for i in range(data.shape[0]):
                if data.ndim == 2:
                    interp_func = interp1d(original_indices, data[i, :], kind='linear')
                    interpolated_data[i, :] = interp_func(new_indices)
                elif data.ndim == 3:
                    for j in range(data.shape[2]):
                        interp_func = interp1d(original_indices, data[i, :, j], kind='linear')
                        interpolated_data[i, :, j] = interp_func(new_indices)
            
            return interpolated_data
    
    def calculate_segment_lengths(self, positions: np.ndarray) -> np.ndarray:
        """
        Calculate segment lengths between consecutive joints
        
        Args:
            positions: Position array of shape (n_joints, n_frames, 2)
            
        Returns:
            Segment lengths array of shape (n_segments, n_frames)
        """
        n_joints, n_frames, _ = positions.shape
        segment_lengths = np.zeros((n_joints - 1, n_frames))
        
        for frame in range(n_frames):
            for segment in range(n_joints - 1):
                point1 = positions[segment, frame, :]
                point2 = positions[segment + 1, frame, :]
                segment_lengths[segment, frame] = self.calculate_distance(point1, point2)
        
        return segment_lengths
    
    def get_range_of_motion(self, angles: np.ndarray) -> dict:
        """
        Calculate range of motion statistics for joint angles
        
        Args:
            angles: Joint angles array of shape (n_joints, n_frames)
            
        Returns:
            Dictionary containing ROM statistics for each joint
        """
        joint_names = ["ankle", "knee", "hip"]  # Assuming 3 main joints
        rom_stats = {}
        
        for i, joint_name in enumerate(joint_names[:angles.shape[0]]):
            joint_angles = np.degrees(angles[i, :])  # Convert to degrees
            rom_stats[joint_name] = {
                'min_angle': float(np.min(joint_angles)),
                'max_angle': float(np.max(joint_angles)),
                'range_of_motion': float(np.max(joint_angles) - np.min(joint_angles)),
                'mean_angle': float(np.mean(joint_angles)),
                'std_angle': float(np.std(joint_angles))
            }
        
        return rom_stats