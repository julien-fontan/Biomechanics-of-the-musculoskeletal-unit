"""
Muscle model module
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, Optional, Tuple
from pathlib import Path


class MuscleModel:
    """
    Biomechanical muscle model implementing Hill-type muscle mechanics
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize the muscle model
        
        Args:
            config: Configuration dictionary for muscle parameters
        """
        self.config = config or {}
        
        # Load muscle characteristic curves
        self._load_muscle_characteristics()
        
        # Tendon parameters
        self.tendon_stiffness = self.config.get('tendon_stiffness', {
            'achilles': 180e3,      # N/m
            'patellar': 569e3       # N/m
        })
        
        self.tendon_slack_lengths = self.config.get('tendon_slack_lengths', {
            'achilles': 0.27,       # m
            'patellar': 0.09        # m
        })
        
        # Muscle insertion points and lever arms
        self.muscle_insertions = self.config.get('muscle_insertions', {
            'calf_muscles': 0.43,   # m (dA)
            'quadriceps': 0.42      # m (dD)
        })
        
        self.lever_arms = self.config.get('lever_arms', {
            'ankle': 0.054,         # m (d1)
            'knee': 0.06           # m (d4)
        })
        
        # Default muscle parameters
        self.default_max_force = self.config.get('default_max_force', 1000.0)  # N
        self.default_optimal_length = self.config.get('default_optimal_length', 0.1)  # m
        self.default_tendon_slack = self.config.get('default_tendon_slack', 0.2)  # m
        self.default_tendon_stiffness = self.config.get('default_tendon_stiffness', 50e3)  # N/m
        self.default_pennation_angle = self.config.get('default_pennation_angle', 0.0)  # rad
    
    def _load_muscle_characteristics(self):
        """
        Load muscle characteristic curves from data files or create default curves
        """
        # Try to load from files, otherwise create default curves
        try:
            # In the original code, these were loaded from CSV files
            # For now, we'll create representative curves
            self._create_default_curves()
        except Exception:
            self._create_default_curves()
    
    def _create_default_curves(self):
        """
        Create default muscle characteristic curves
        """
        # Active force-length relationship
        lengths = np.linspace(0.5, 1.5, 100)
        # Gaussian-like curve centered at optimal length (1.0)
        afl_values = np.exp(-((lengths - 1.0) / 0.15) ** 2)
        self.active_force_length = np.array([lengths, afl_values])
        
        # Passive force-length relationship  
        # Exponential curve starting from rest length
        pfl_values = np.where(lengths > 1.0, 
                             np.exp(3 * (lengths - 1.0)) - 1, 
                             np.zeros_like(lengths))
        self.passive_force_length = np.array([lengths, pfl_values])
        
        # Force-velocity relationship
        velocities = np.linspace(-1.0, 1.0, 100)
        # Hill's equation approximation
        fv_values = np.where(velocities <= 0,
                           (1.0 + velocities) / (1.0 - velocities / 4.0),
                           (1.0 - 0.25 * velocities) / (1.0 + velocities))
        fv_values = np.clip(fv_values, 0.0, 1.8)  # Physiological limits
        self.force_velocity = np.array([velocities, fv_values])
    
    def _interpolate_curve(self, curve_data: np.ndarray, x_value: float) -> float:
        """
        Interpolate value from a curve using nearest neighbor
        
        Args:
            curve_data: 2D array where first row is x-values, second row is y-values
            x_value: X-value to interpolate
            
        Returns:
            Interpolated y-value
        """
        x_array, y_array = curve_data[0], curve_data[1]
        
        # Find nearest index
        idx = np.abs(x_array - x_value).argmin()
        
        return y_array[idx]
    
    def calculate_muscle_force(self, output_force: float, activation: float,
                             total_length: float, total_velocity: float,
                             max_force: float, optimal_muscle_length: float,
                             tendon_slack_length: float, tendon_stiffness: float,
                             pennation_angle: float = 0.0) -> float:
        """
        Calculate muscle force using Hill-type muscle model
        
        Args:
            output_force: Target output force
            activation: Muscle activation level (0-1)
            total_length: Total muscle-tendon unit length
            total_velocity: Total muscle-tendon unit velocity
            max_force: Maximum isometric force
            optimal_muscle_length: Optimal muscle fiber length
            tendon_slack_length: Tendon slack length
            tendon_stiffness: Tendon stiffness
            pennation_angle: Pennation angle in radians
            
        Returns:
            Calculated muscle force
        """
        # Ensure minimum activation to avoid discontinuities
        activation = max(activation, 0.01)
        
        # Calculate tendon length from force equilibrium
        tendon_length = (-output_force / tendon_stiffness + tendon_slack_length) / np.cos(pennation_angle)
        
        # Calculate muscle fiber length (normalized)
        muscle_fiber_length = (total_length - tendon_length) / optimal_muscle_length
        
        # Ensure minimum muscle length
        muscle_fiber_length = max(muscle_fiber_length, 0.1)
        
        # Get force multipliers from characteristic curves
        force_length_active = self._interpolate_curve(self.active_force_length, muscle_fiber_length)
        force_length_passive = self._interpolate_curve(self.passive_force_length, muscle_fiber_length)
        force_velocity_multiplier = self._interpolate_curve(self.force_velocity, total_velocity)
        
        # Calculate total muscle force
        active_force = activation * force_length_active * force_velocity_multiplier
        passive_force = force_length_passive
        total_force_normalized = active_force + passive_force
        
        muscle_force = max_force * total_force_normalized
        
        return muscle_force
    
    def calculate_muscle_forces(self, joint_angles: np.ndarray,
                              angular_velocities: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Calculate muscle forces for all muscles in the model
        
        Args:
            joint_angles: Joint angles array
            angular_velocities: Angular velocities array
            
        Returns:
            Dictionary containing muscle forces for each muscle group
        """
        n_frames = joint_angles.shape[1] if joint_angles.ndim > 1 else len(joint_angles)
        
        muscle_forces = {
            'calf_muscles': np.zeros(n_frames),
            'quadriceps': np.zeros(n_frames),
            'total_ankle_moment': np.zeros(n_frames),
            'total_knee_moment': np.zeros(n_frames)
        }
        
        # Default activation pattern (could be optimized based on joint kinematics)
        default_activation = 0.3
        
        for frame in range(n_frames):
            # Calf muscles (affecting ankle)
            ankle_angle = joint_angles[0, frame] if joint_angles.ndim > 1 else joint_angles[frame]
            ankle_velocity = angular_velocities[0, frame] if angular_velocities.ndim > 1 else angular_velocities[frame]
            
            # Estimate muscle-tendon unit length from joint angle
            # This is a simplified relationship - in reality, this would be more complex
            mtu_length_calf = self.muscle_insertions['calf_muscles'] * (1 + 0.1 * np.sin(ankle_angle))
            
            muscle_forces['calf_muscles'][frame] = self.calculate_muscle_force(
                output_force=0,  # No target force for this example
                activation=default_activation,
                total_length=mtu_length_calf,
                total_velocity=ankle_velocity * 0.1,  # Approximate velocity scaling
                max_force=self.default_max_force,
                optimal_muscle_length=self.default_optimal_length,
                tendon_slack_length=self.tendon_slack_lengths['achilles'],
                tendon_stiffness=self.tendon_stiffness['achilles']
            )
            
            # Quadriceps (affecting knee)
            if joint_angles.shape[0] > 1:  # Check if knee angle is available
                knee_angle = joint_angles[1, frame]
                knee_velocity = angular_velocities[1, frame]
                
                mtu_length_quad = self.muscle_insertions['quadriceps'] * (1 + 0.1 * np.sin(knee_angle))
                
                muscle_forces['quadriceps'][frame] = self.calculate_muscle_force(
                    output_force=0,
                    activation=default_activation,
                    total_length=mtu_length_quad,
                    total_velocity=knee_velocity * 0.1,
                    max_force=self.default_max_force * 2,  # Quadriceps is stronger
                    optimal_muscle_length=self.default_optimal_length * 1.5,
                    tendon_slack_length=self.tendon_slack_lengths['patellar'],
                    tendon_stiffness=self.tendon_stiffness['patellar']
                )
            
            # Calculate joint moments
            muscle_forces['total_ankle_moment'][frame] = (
                muscle_forces['calf_muscles'][frame] * self.lever_arms['ankle']
            )
            
            muscle_forces['total_knee_moment'][frame] = (
                muscle_forces['quadriceps'][frame] * self.lever_arms['knee']
            )
        
        return muscle_forces
    
    def optimize_muscle_activations(self, target_moments: np.ndarray,
                                  joint_angles: np.ndarray,
                                  angular_velocities: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Optimize muscle activations to match target joint moments
        
        This is a simplified optimization - in practice, this would use
        more sophisticated optimization algorithms
        
        Args:
            target_moments: Target joint moments
            joint_angles: Joint angles
            angular_velocities: Angular velocities
            
        Returns:
            Optimized muscle activations
        """
        n_frames = target_moments.shape[1] if target_moments.ndim > 1 else len(target_moments)
        
        activations = {
            'calf_muscles': np.zeros(n_frames),
            'quadriceps': np.zeros(n_frames)
        }
        
        # Simple proportional controller for activation
        for frame in range(n_frames):
            # Ankle moment control
            if target_moments.ndim > 1 and target_moments.shape[0] > 0:
                target_ankle_moment = target_moments[0, frame]
                max_ankle_moment = self.default_max_force * self.lever_arms['ankle']
                activations['calf_muscles'][frame] = np.clip(
                    abs(target_ankle_moment) / max_ankle_moment, 0.01, 1.0
                )
            
            # Knee moment control  
            if target_moments.ndim > 1 and target_moments.shape[0] > 1:
                target_knee_moment = target_moments[1, frame]
                max_knee_moment = self.default_max_force * 2 * self.lever_arms['knee']
                activations['quadriceps'][frame] = np.clip(
                    abs(target_knee_moment) / max_knee_moment, 0.01, 1.0
                )
        
        return activations
    
    def plot_muscle_characteristics(self, save_path: Optional[str] = None):
        """
        Plot muscle characteristic curves
        
        Args:
            save_path: Optional path to save the plot
        """
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        
        # Active force-length relationship
        axes[0].plot(self.active_force_length[0], self.active_force_length[1], 'b-', linewidth=2)
        axes[0].set_xlabel('Normalized Muscle Length')
        axes[0].set_ylabel('Normalized Active Force')
        axes[0].set_title('Active Force-Length Relationship')
        axes[0].grid(True)
        
        # Passive force-length relationship
        axes[1].plot(self.passive_force_length[0], self.passive_force_length[1], 'r-', linewidth=2)
        axes[1].set_xlabel('Normalized Muscle Length')
        axes[1].set_ylabel('Normalized Passive Force')
        axes[1].set_title('Passive Force-Length Relationship')
        axes[1].grid(True)
        
        # Force-velocity relationship
        axes[2].plot(self.force_velocity[0], self.force_velocity[1], 'g-', linewidth=2)
        axes[2].set_xlabel('Normalized Velocity')
        axes[2].set_ylabel('Force Multiplier')
        axes[2].set_title('Force-Velocity Relationship')
        axes[2].grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def get_muscle_parameters_summary(self) -> Dict[str, any]:
        """
        Get summary of muscle model parameters
        
        Returns:
            Dictionary containing muscle model parameters
        """
        return {
            'tendon_parameters': {
                'stiffness': self.tendon_stiffness,
                'slack_lengths': self.tendon_slack_lengths
            },
            'muscle_geometry': {
                'insertions': self.muscle_insertions,
                'lever_arms': self.lever_arms
            },
            'default_parameters': {
                'max_force': self.default_max_force,
                'optimal_length': self.default_optimal_length,
                'tendon_slack': self.default_tendon_slack,
                'tendon_stiffness': self.default_tendon_stiffness,
                'pennation_angle': self.default_pennation_angle
            }
        }