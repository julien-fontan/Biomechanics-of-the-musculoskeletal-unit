"""
Main biomechanics system orchestrator
"""

import numpy as np
from typing import Optional, Dict, List, Tuple
from pathlib import Path

from .kinematics import KinematicsAnalyzer
from .dynamics import DynamicsAnalyzer
from .muscle_model import MuscleModel
from ..utils.data_loader import DataLoader
from ..utils.config import BiomechanicsConfig


class BiomechanicsSystem:
    """
    Main orchestrator class for biomechanical analysis
    
    This class coordinates all the different components of the biomechanical analysis:
    - Data loading and preprocessing
    - Kinematic analysis
    - Dynamic analysis
    - Muscle modeling
    - Results aggregation
    """
    
    def __init__(self, config: Optional[BiomechanicsConfig] = None):
        """
        Initialize the biomechanics system
        
        Args:
            config: Configuration object containing system parameters
        """
        self.config = config or BiomechanicsConfig()
        
        # Initialize subsystems
        self.kinematics = KinematicsAnalyzer(self.config.kinematics)
        self.dynamics = DynamicsAnalyzer(self.config.dynamics)
        self.muscle_model = MuscleModel(self.config.muscle)
        self.data_loader = DataLoader(self.config.data)
        
        # Data storage
        self.positions: Optional[np.ndarray] = None
        self.angles: Optional[np.ndarray] = None
        self.velocities: Optional[np.ndarray] = None
        self.accelerations: Optional[np.ndarray] = None
        self.forces: Optional[np.ndarray] = None
        self.muscle_forces: Optional[Dict[str, np.ndarray]] = None
        
        # Joint labels in English
        self.joint_labels = ["metatarsal", "ankle", "knee", "hip", "shoulder"]
        self.joint_colors = ["dodgerblue", "blue", "green", "red", "orange"]
    
    def load_data(self, data_path: str, start_frame: int = 0, end_frame: Optional[int] = None) -> None:
        """
        Load motion capture data
        
        Args:
            data_path: Path to the motion data file
            start_frame: Starting frame index
            end_frame: Ending frame index (None for all frames)
        """
        self.positions = self.data_loader.load_positions(data_path, start_frame, end_frame)
        print(f"Loaded position data with shape: {self.positions.shape}")
    
    def analyze_kinematics(self) -> Dict[str, np.ndarray]:
        """
        Perform kinematic analysis on the loaded data
        
        Returns:
            Dictionary containing kinematic results (angles, velocities, accelerations)
        """
        if self.positions is None:
            raise ValueError("No position data loaded. Call load_data() first.")
        
        # Calculate angles
        self.angles = self.kinematics.calculate_joint_angles(self.positions)
        
        # Calculate velocities and accelerations
        self.velocities = self.kinematics.calculate_velocities(self.positions)
        self.accelerations = self.kinematics.calculate_accelerations(self.velocities)
        
        return {
            'angles': self.angles,
            'velocities': self.velocities,
            'accelerations': self.accelerations
        }
    
    def analyze_dynamics(self) -> Dict[str, np.ndarray]:
        """
        Perform dynamic analysis
        
        Returns:
            Dictionary containing dynamic results (forces, torques, energies)
        """
        if self.angles is None or self.velocities is None or self.accelerations is None:
            raise ValueError("Kinematic analysis must be performed first.")
        
        # Calculate joint torques and forces
        results = self.dynamics.inverse_dynamics(
            self.angles, self.velocities, self.accelerations
        )
        
        self.forces = results
        return results
    
    def analyze_muscle_forces(self) -> Dict[str, np.ndarray]:
        """
        Analyze muscle forces using the muscle model
        
        Returns:
            Dictionary containing muscle force results
        """
        if self.angles is None or self.velocities is None:
            raise ValueError("Kinematic analysis must be performed first.")
        
        self.muscle_forces = self.muscle_model.calculate_muscle_forces(
            self.angles, self.velocities
        )
        
        return self.muscle_forces
    
    def run_complete_analysis(self, data_path: str, start_frame: int = 0, 
                            end_frame: Optional[int] = None) -> Dict[str, any]:
        """
        Run complete biomechanical analysis pipeline
        
        Args:
            data_path: Path to the motion data file
            start_frame: Starting frame index
            end_frame: Ending frame index
            
        Returns:
            Complete analysis results
        """
        print("Starting complete biomechanical analysis...")
        
        # Load data
        print("1. Loading motion data...")
        self.load_data(data_path, start_frame, end_frame)
        
        # Kinematic analysis
        print("2. Performing kinematic analysis...")
        kinematics_results = self.analyze_kinematics()
        
        # Dynamic analysis
        print("3. Performing dynamic analysis...")
        dynamics_results = self.analyze_dynamics()
        
        # Muscle analysis
        print("4. Analyzing muscle forces...")
        muscle_results = self.analyze_muscle_forces()
        
        print("Analysis complete!")
        
        return {
            'kinematics': kinematics_results,
            'dynamics': dynamics_results,
            'muscle': muscle_results,
            'metadata': {
                'joint_labels': self.joint_labels,
                'joint_colors': self.joint_colors,
                'config': self.config.to_dict()
            }
        }
    
    def get_summary_statistics(self) -> Dict[str, any]:
        """
        Get summary statistics of the analysis
        
        Returns:
            Dictionary containing summary statistics
        """
        if self.positions is None:
            return {"error": "No data loaded"}
        
        summary = {
            'data_shape': self.positions.shape,
            'num_joints': self.positions.shape[0],
            'num_frames': self.positions.shape[1],
            'joint_labels': self.joint_labels,
        }
        
        if self.angles is not None:
            summary['angle_range'] = {
                'min': float(np.min(self.angles)),
                'max': float(np.max(self.angles)),
                'mean': float(np.mean(self.angles)),
                'std': float(np.std(self.angles))
            }
        
        if self.velocities is not None:
            summary['velocity_range'] = {
                'min': float(np.min(self.velocities)),
                'max': float(np.max(self.velocities)),
                'mean': float(np.mean(self.velocities)),
                'std': float(np.std(self.velocities))
            }
        
        return summary