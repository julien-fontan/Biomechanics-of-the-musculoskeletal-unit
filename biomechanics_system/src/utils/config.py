"""
Configuration management for biomechanics system
"""

from typing import Dict, Any, Optional
import json
from pathlib import Path


class BiomechanicsConfig:
    """
    Configuration class for the biomechanics analysis system
    """
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize configuration
        
        Args:
            config_file: Optional path to configuration JSON file
        """
        # Default configuration
        self._config = {
            'data': {
                'default_path': 'C:\\Users\\juli1\\Bureau\\Vidéo\\traité\\',
                'sampling_rate': 80.0,  # Hz
                'start_frame': 600,
                'file_extension': '.npy'
            },
            'kinematics': {
                'filter_cutoff': 6.0,  # Hz
                'filter_order': 5,
                'sampling_rate': 80.0,  # Hz
                'interpolation_method': 'linear'
            },
            'dynamics': {
                'gravity': 9.81,  # m/s²
                'segment_masses': {
                    'foot': 2.685,      # kg
                    'shank': 6.775,     # kg  
                    'thigh': 23.04      # kg
                },
                'moments_of_inertia': {
                    'foot': 0.0393,     # kg⋅m²
                    'shank': 0.1221,    # kg⋅m²
                    'thigh': 1.095      # kg⋅m²
                },
                'segment_lengths': {
                    'foot': 0.13,       # m
                    'shank': 0.43,      # m
                    'thigh': 0.42       # m
                },
                'center_of_mass_ratios': {
                    'foot': 0.6,
                    'shank': 0.6,
                    'thigh': 0.6
                },
                'foot_length': 0.13,    # m
                'foot_height': 0.06     # m
            },
            'muscle': {
                'tendon_stiffness': {
                    'achilles': 180e3,      # N/m
                    'patellar': 569e3       # N/m
                },
                'tendon_slack_lengths': {
                    'achilles': 0.27,       # m
                    'patellar': 0.09        # m
                },
                'muscle_insertions': {
                    'calf_muscles': 0.43,   # m
                    'quadriceps': 0.42      # m
                },
                'lever_arms': {
                    'ankle': 0.054,         # m
                    'knee': 0.06           # m
                },
                'default_max_force': 1000.0,           # N
                'default_optimal_length': 0.1,         # m
                'default_tendon_slack': 0.2,           # m
                'default_tendon_stiffness': 50e3,      # N/m
                'default_pennation_angle': 0.0         # rad
            },
            'visualization': {
                'joint_labels': ["metatarsal", "ankle", "knee", "hip", "shoulder"],
                'joint_colors': ["dodgerblue", "blue", "green", "red", "orange"],
                'animation_interval': 40,  # ms
                'figure_size': (8, 6),
                'dpi': 300,
                'line_width': 2,
                'marker_size': 10
            },
            'processing': {
                'mask_parameters': {
                    'num_frames': 45,
                    'resize_dimensions': (400, 700)
                },
                'hsv_ranges': {
                    'default_lower': [0, 0, 0],
                    'default_upper': [179, 255, 255]
                }
            }
        }
        
        # Load from file if provided
        if config_file:
            self.load_config(config_file)
    
    @property
    def data(self) -> Dict[str, Any]:
        """Get data configuration"""
        return self._config['data']
    
    @property
    def kinematics(self) -> Dict[str, Any]:
        """Get kinematics configuration"""
        return self._config['kinematics']
    
    @property
    def dynamics(self) -> Dict[str, Any]:
        """Get dynamics configuration"""
        return self._config['dynamics']
    
    @property
    def muscle(self) -> Dict[str, Any]:
        """Get muscle configuration"""
        return self._config['muscle']
    
    @property
    def visualization(self) -> Dict[str, Any]:
        """Get visualization configuration"""
        return self._config['visualization']
    
    @property
    def processing(self) -> Dict[str, Any]:
        """Get processing configuration"""
        return self._config['processing']
    
    def load_config(self, config_file: str) -> None:
        """
        Load configuration from JSON file
        
        Args:
            config_file: Path to configuration file
        """
        config_path = Path(config_file)
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                loaded_config = json.load(f)
                self._merge_config(loaded_config)
        else:
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
    
    def save_config(self, config_file: str) -> None:
        """
        Save current configuration to JSON file
        
        Args:
            config_file: Path to save configuration file
        """
        config_path = Path(config_file)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)
    
    def _merge_config(self, new_config: Dict[str, Any]) -> None:
        """
        Merge new configuration with existing configuration
        
        Args:
            new_config: New configuration dictionary
        """
        def merge_dict(base: Dict, update: Dict) -> Dict:
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    merge_dict(base[key], value)
                else:
                    base[key] = value
            return base
        
        merge_dict(self._config, new_config)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        
        Args:
            key: Configuration key (e.g., 'kinematics.filter_cutoff')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value using dot notation
        
        Args:
            key: Configuration key (e.g., 'kinematics.filter_cutoff')
            value: Value to set
        """
        keys = key.split('.')
        config = self._config
        
        # Navigate to the parent dictionary
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Get configuration as dictionary
        
        Returns:
            Configuration dictionary
        """
        return self._config.copy()
    
    def update_anthropometric_data(self, subject_mass: float, subject_height: float) -> None:
        """
        Update anthropometric data based on subject characteristics
        
        Args:
            subject_mass: Subject mass in kg
            subject_height: Subject height in m
        """
        # Standard anthropometric proportions (Winter, 2009)
        proportions = {
            'foot': {'mass': 0.0145, 'length': 0.152},
            'shank': {'mass': 0.0465, 'length': 0.246},  
            'thigh': {'mass': 0.100, 'length': 0.245}
        }
        
        # Update segment masses
        for segment, prop in proportions.items():
            self._config['dynamics']['segment_masses'][segment] = subject_mass * prop['mass']
            self._config['dynamics']['segment_lengths'][segment] = subject_height * prop['length']
        
        # Update moments of inertia (approximated as rods)
        for segment in proportions.keys():
            mass = self._config['dynamics']['segment_masses'][segment]
            length = self._config['dynamics']['segment_lengths'][segment]
            # Moment of inertia about center of mass for a rod: I = (1/12) * m * L²
            self._config['dynamics']['moments_of_inertia'][segment] = (1/12) * mass * (length ** 2)
    
    def validate_config(self) -> bool:
        """
        Validate configuration parameters
        
        Returns:
            True if configuration is valid
        """
        required_sections = ['data', 'kinematics', 'dynamics', 'muscle', 'visualization', 'processing']
        
        for section in required_sections:
            if section not in self._config:
                print(f"Missing required configuration section: {section}")
                return False
        
        # Validate numerical parameters
        numeric_checks = [
            ('kinematics.filter_cutoff', lambda x: x > 0),
            ('kinematics.sampling_rate', lambda x: x > 0),
            ('dynamics.gravity', lambda x: x > 0),
            ('muscle.default_max_force', lambda x: x > 0)
        ]
        
        for key, check in numeric_checks:
            value = self.get(key)
            if value is None or not check(value):
                print(f"Invalid configuration value for {key}: {value}")
                return False
        
        return True
    
    def __str__(self) -> str:
        """String representation of configuration"""
        return json.dumps(self._config, indent=2)
    
    def __repr__(self) -> str:
        """String representation of configuration"""
        return f"BiomechanicsConfig({len(self._config)} sections)"