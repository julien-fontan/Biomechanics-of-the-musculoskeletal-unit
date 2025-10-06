"""
Dynamics analysis module
"""

import numpy as np
from typing import Dict, Optional, Tuple
from scipy.signal import butter, filtfilt


class DynamicsAnalyzer:
    """
    Handles dynamic analysis including forces, torques, and energy calculations
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize the dynamics analyzer
        
        Args:
            config: Configuration dictionary for dynamics parameters
        """
        self.config = config or {}
        
        # Anthropometric parameters (default values for adult male)
        self.segment_masses = self.config.get('segment_masses', {
            'foot': 2.685,      # kg
            'shank': 6.775,     # kg  
            'thigh': 23.04      # kg (46.08/2 assuming bilateral)
        })
        
        self.moments_of_inertia = self.config.get('moments_of_inertia', {
            'foot': 0.0393,     # kg⋅m²
            'shank': 0.1221,    # kg⋅m²
            'thigh': 1.095      # kg⋅m² (1.08234 + 2*0.01327)
        })
        
        self.segment_lengths = self.config.get('segment_lengths', {
            'foot': 0.13,       # m
            'shank': 0.43,      # m
            'thigh': 0.42       # m
        })
        
        self.center_of_mass_ratios = self.config.get('center_of_mass_ratios', {
            'foot': 0.6,        # 3/5 of segment length
            'shank': 0.6,       # 3/5 of segment length
            'thigh': 0.6        # 3/5 of segment length
        })
        
        # Physical constants
        self.gravity = self.config.get('gravity', 9.81)  # m/s²
        
        # Foot dimensions
        self.foot_length = self.config.get('foot_length', 0.13)  # m
        self.foot_height = self.config.get('foot_height', 0.06)  # m
    
    def calculate_center_of_mass_positions(self, joint_positions: np.ndarray) -> np.ndarray:
        """
        Calculate center of mass positions for each segment
        
        Args:
            joint_positions: Joint positions array of shape (n_joints, n_frames, 2)
            
        Returns:
            Center of mass positions array of shape (n_segments, n_frames, 2)
        """
        n_joints, n_frames, _ = joint_positions.shape
        n_segments = n_joints - 1
        com_positions = np.zeros((n_segments, n_frames, 2))
        
        segment_names = ['foot', 'shank', 'thigh']
        
        for segment_idx in range(n_segments):
            segment_name = segment_names[min(segment_idx, len(segment_names) - 1)]
            com_ratio = self.center_of_mass_ratios[segment_name]
            
            # Calculate COM position as weighted average of joint positions
            proximal_joint = joint_positions[segment_idx, :, :]
            distal_joint = joint_positions[segment_idx + 1, :, :]
            
            com_positions[segment_idx, :, :] = (
                proximal_joint * (1 - com_ratio) + distal_joint * com_ratio
            )
        
        return com_positions
    
    def calculate_segment_angles(self, joint_positions: np.ndarray) -> np.ndarray:
        """
        Calculate segment angles relative to horizontal
        
        Args:
            joint_positions: Joint positions array of shape (n_joints, n_frames, 2)
            
        Returns:
            Segment angles array of shape (n_segments, n_frames)
        """
        n_joints, n_frames, _ = joint_positions.shape
        n_segments = n_joints - 1
        segment_angles = np.zeros((n_segments, n_frames))
        
        for segment_idx in range(n_segments):
            proximal_joint = joint_positions[segment_idx, :, :]
            distal_joint = joint_positions[segment_idx + 1, :, :]
            
            # Calculate angle of segment relative to horizontal
            dx = distal_joint[:, 0] - proximal_joint[:, 0]
            dy = distal_joint[:, 1] - proximal_joint[:, 1]
            
            segment_angles[segment_idx, :] = np.arctan2(dy, dx)
        
        return segment_angles
    
    def calculate_segment_angular_velocities(self, segment_angles: np.ndarray, 
                                           sampling_rate: float = 80.0) -> np.ndarray:
        """
        Calculate segment angular velocities
        
        Args:
            segment_angles: Segment angles array of shape (n_segments, n_frames)
            sampling_rate: Sampling rate in Hz
            
        Returns:
            Angular velocities array of shape (n_segments, n_frames)
        """
        return np.gradient(segment_angles, axis=1) * sampling_rate
    
    def calculate_segment_angular_accelerations(self, angular_velocities: np.ndarray,
                                              sampling_rate: float = 80.0) -> np.ndarray:
        """
        Calculate segment angular accelerations
        
        Args:
            angular_velocities: Angular velocities array of shape (n_segments, n_frames)
            sampling_rate: Sampling rate in Hz
            
        Returns:
            Angular accelerations array of shape (n_segments, n_frames)
        """
        return np.gradient(angular_velocities, axis=1) * sampling_rate
    
    def inverse_dynamics(self, joint_angles: np.ndarray, angular_velocities: np.ndarray,
                        angular_accelerations: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Perform inverse dynamics analysis using Newton-Euler equations
        
        Args:
            joint_angles: Joint angles array
            angular_velocities: Angular velocities array
            angular_accelerations: Angular accelerations array
            
        Returns:
            Dictionary containing forces and torques
        """
        n_segments, n_frames = joint_angles.shape[:2]
        
        # Initialize result arrays
        joint_forces = np.zeros((n_segments + 1, n_frames, 2))
        joint_torques = np.zeros((n_segments, n_frames))
        
        segment_names = ['foot', 'shank', 'thigh']
        
        # Calculate forces and torques for each segment
        for segment_idx in range(n_segments):
            segment_name = segment_names[min(segment_idx, len(segment_names) - 1)]
            
            mass = self.segment_masses[segment_name]
            inertia = self.moments_of_inertia[segment_name]
            
            # Calculate gravitational force
            gravitational_force = np.array([0, -mass * self.gravity])
            
            # For this simplified model, we'll use the gravitational force
            # In a complete implementation, you would solve the full Newton-Euler equations
            joint_forces[segment_idx, :, :] = gravitational_force
            
            # Calculate joint torques (simplified)
            if segment_idx < len(angular_accelerations):
                joint_torques[segment_idx, :] = inertia * angular_accelerations[segment_idx, :]
        
        return {
            'joint_forces': joint_forces,
            'joint_torques': joint_torques,
            'segment_masses': self.segment_masses,
            'moments_of_inertia': self.moments_of_inertia
        }
    
    def calculate_kinetic_energy(self, com_velocities: np.ndarray,
                               angular_velocities: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Calculate kinetic energy (translational and rotational)
        
        Args:
            com_velocities: Center of mass velocities array
            angular_velocities: Angular velocities array
            
        Returns:
            Dictionary containing kinetic energy components
        """
        n_segments, n_frames = angular_velocities.shape
        segment_names = ['foot', 'shank', 'thigh']
        
        translational_ke = np.zeros((n_segments, n_frames))
        rotational_ke = np.zeros((n_segments, n_frames))
        
        for segment_idx in range(n_segments):
            segment_name = segment_names[min(segment_idx, len(segment_names) - 1)]
            
            mass = self.segment_masses[segment_name]
            inertia = self.moments_of_inertia[segment_name]
            
            # Translational kinetic energy: 1/2 * m * v²
            velocity_magnitude_squared = np.sum(com_velocities[segment_idx, :, :] ** 2, axis=1)
            translational_ke[segment_idx, :] = 0.5 * mass * velocity_magnitude_squared
            
            # Rotational kinetic energy: 1/2 * I * ω²
            rotational_ke[segment_idx, :] = 0.5 * inertia * (angular_velocities[segment_idx, :] ** 2)
        
        total_ke = translational_ke + rotational_ke
        
        return {
            'translational': translational_ke,
            'rotational': rotational_ke,
            'total': total_ke,
            'total_system': np.sum(total_ke, axis=0)
        }
    
    def calculate_potential_energy(self, com_positions: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Calculate gravitational potential energy
        
        Args:
            com_positions: Center of mass positions array
            
        Returns:
            Dictionary containing potential energy components
        """
        n_segments, n_frames, _ = com_positions.shape
        segment_names = ['foot', 'shank', 'thigh']
        
        potential_energy = np.zeros((n_segments, n_frames))
        
        for segment_idx in range(n_segments):
            segment_name = segment_names[min(segment_idx, len(segment_names) - 1)]
            mass = self.segment_masses[segment_name]
            
            # Potential energy: m * g * h (using y-coordinate as height)
            heights = com_positions[segment_idx, :, 1]
            potential_energy[segment_idx, :] = mass * self.gravity * heights
        
        return {
            'segments': potential_energy,
            'total_system': np.sum(potential_energy, axis=0)
        }
    
    def calculate_mechanical_power(self, joint_torques: np.ndarray,
                                 angular_velocities: np.ndarray) -> np.ndarray:
        """
        Calculate mechanical power at joints
        
        Args:
            joint_torques: Joint torques array
            angular_velocities: Angular velocities array
            
        Returns:
            Power array
        """
        # Power = Torque × Angular velocity
        return joint_torques * angular_velocities
    
    def get_dynamics_summary(self, dynamics_results: Dict[str, np.ndarray]) -> Dict[str, any]:
        """
        Get summary statistics of dynamics analysis
        
        Args:
            dynamics_results: Results from inverse dynamics analysis
            
        Returns:
            Summary statistics dictionary
        """
        summary = {}
        
        if 'joint_torques' in dynamics_results:
            torques = dynamics_results['joint_torques']
            summary['joint_torques'] = {
                'max': float(np.max(np.abs(torques))),
                'mean': float(np.mean(np.abs(torques))),
                'std': float(np.std(torques))
            }
        
        if 'joint_forces' in dynamics_results:
            forces = dynamics_results['joint_forces']
            force_magnitudes = np.sqrt(np.sum(forces ** 2, axis=2))
            summary['joint_forces'] = {
                'max': float(np.max(force_magnitudes)),
                'mean': float(np.mean(force_magnitudes)),
                'std': float(np.std(force_magnitudes))
            }
        
        summary['anthropometric_data'] = {
            'segment_masses': self.segment_masses,
            'moments_of_inertia': self.moments_of_inertia,
            'segment_lengths': self.segment_lengths
        }
        
        return summary