# Biomechanics Analysis System

A professional object-oriented framework for biomechanical analysis of musculoskeletal systems.

## Overview

This system provides a comprehensive, modular, and extensible platform for analyzing human movement biomechanics. It replaces the previous linear programming approach with a professional object-oriented architecture that separates concerns, improves maintainability, and follows industry best practices.

## Key Features

- **Object-Oriented Architecture**: Clean separation of concerns with dedicated classes for each analysis component
- **Professional Configuration Management**: Centralized configuration system with validation
- **Comprehensive Analysis Pipeline**: Kinematics, dynamics, and muscle force analysis
- **Advanced Visualization**: Interactive animations and comprehensive plotting capabilities
- **Image Processing**: Motion capture analysis and HSV masking tools
- **Modular Design**: Easy to extend and customize for specific research needs
- **English Naming Conventions**: Professional naming throughout the codebase

## System Architecture

```
biomechanics_system/
├── src/                          # Source code
│   ├── core/                     # Core analysis modules
│   │   ├── biomechanics.py       # Main system orchestrator
│   │   ├── kinematics.py         # Kinematic analysis
│   │   ├── dynamics.py           # Dynamic analysis
│   │   └── muscle_model.py       # Hill-type muscle modeling
│   ├── visualization/            # Visualization components
│   │   ├── animator.py           # Animation and plotting
│   │   └── plotter.py            # Static plotting utilities
│   ├── processing/               # Image processing
│   │   └── image_processor.py    # Motion capture processing
│   └── utils/                    # Utility modules
│       ├── config.py             # Configuration management
│       ├── data_loader.py        # Data loading utilities
│       └── file_utils.py         # File operation utilities
├── data/                         # Data storage
│   ├── raw/                      # Raw motion capture data
│   └── processed/                # Processed analysis results
├── assets/                       # Static assets
│   └── images/                   # Image files
├── docs/                         # Documentation
├── tests/                        # Unit tests
├── notebooks/                    # Jupyter notebooks
└── main.py                       # Main application entry
```

## Installation and Setup

### Prerequisites

- Python 3.8 or higher
- Required packages (install via pip):

```bash
pip install numpy matplotlib scipy opencv-python tk
```

### Quick Start

1. **Clone or download the system**:
   ```bash
   cd "biomechanics_system"
   ```

2. **Run the main demonstration**:
   ```bash
   python main.py
   ```

3. **Use the Jupyter notebook**:
   ```bash
   jupyter notebook notebooks/biomechanics_analysis.ipynb
   ```

## Usage Examples

### Basic Analysis Pipeline

```python
from src.core.biomechanics import BiomechanicsSystem
from src.utils.config import BiomechanicsConfig

# Initialize system
config = BiomechanicsConfig()
bio_system = BiomechanicsSystem(config)

# Load data
bio_system.load_data("your_data_file")

# Perform complete analysis
results = bio_system.run_complete_analysis("data_path")

# Access results
kinematics = results['kinematics']
dynamics = results['dynamics'] 
muscle_forces = results['muscle']
```

### Custom Configuration

```python
# Create custom configuration
config = BiomechanicsConfig()
config.set('kinematics.filter_cutoff', 8.0)  # Custom filter
config.set('dynamics.gravity', 9.81)         # Custom gravity

# Update anthropometric data
config.update_anthropometric_data(
    subject_mass=70.0,    # kg
    subject_height=1.75   # m
)

# Save configuration
config.save_config('my_config.json')
```

### Visualization

```python
from src.visualization.animator import BiomechanicsAnimator

# Create animator
animator = BiomechanicsAnimator(config.visualization)

# Create animation
animation = animator.create_stick_figure_animation(
    positions, 
    save_path='motion.gif'
)

# Create multi-frame plot
fig = animator.create_multi_frame_plot(positions, num_frames=5)

# Create trajectory plot
fig = animator.create_trajectory_plot(positions, joint_indices=[0, 1, 2])
```

### Individual Component Usage

```python
# Kinematics only
from src.core.kinematics import KinematicsAnalyzer

kinematics = KinematicsAnalyzer(config.kinematics)
angles = kinematics.calculate_joint_angles(positions)
velocities = kinematics.calculate_velocities(positions)

# Dynamics only
from src.core.dynamics import DynamicsAnalyzer

dynamics = DynamicsAnalyzer(config.dynamics)
results = dynamics.inverse_dynamics(angles, velocities, accelerations)

# Muscle modeling only
from src.core.muscle_model import MuscleModel

muscle_model = MuscleModel(config.muscle)
muscle_forces = muscle_model.calculate_muscle_forces(angles, velocities)
```

## Configuration

The system uses a centralized configuration approach. Key configuration sections:

### Data Configuration
```python
'data': {
    'default_path': 'C:\\path\\to\\data\\',
    'sampling_rate': 80.0,  # Hz
    'start_frame': 600,
    'file_extension': '.npy'
}
```

### Kinematics Configuration
```python
'kinematics': {
    'filter_cutoff': 6.0,     # Hz
    'filter_order': 5,
    'sampling_rate': 80.0,    # Hz
    'interpolation_method': 'linear'
}
```

### Dynamics Configuration
```python
'dynamics': {
    'gravity': 9.81,          # m/s²
    'segment_masses': {       # kg
        'foot': 2.685,
        'shank': 6.775,
        'thigh': 23.04
    },
    # ... more parameters
}
```

### Muscle Configuration
```python
'muscle': {
    'tendon_stiffness': {     # N/m
        'achilles': 180e3,
        'patellar': 569e3
    },
    'default_max_force': 1000.0,  # N
    # ... more parameters
}
```

## Data Format

### Position Data
- **Format**: NumPy array (.npy files)
- **Shape**: (n_joints, n_frames, 2)
- **Coordinates**: [x, y] positions in meters
- **Joint Order**: [metatarsal, ankle, knee, hip, shoulder]

### Example Data Loading
```python
# Load from numbered file
bio_system.load_data("12")  # Loads "12_pos.npy"

# Load specific file
bio_system.load_data("experiment_001_pos.npy")

# Load with frame range
bio_system.load_data("data", start_frame=100, end_frame=500)
```

## Analysis Components

### 1. Kinematics Analyzer
- Joint angle calculations using oriented angles
- Velocity and acceleration computation with filtering
- Range of motion analysis
- Data interpolation and resampling

### 2. Dynamics Analyzer
- Inverse dynamics using Newton-Euler equations
- Joint force and torque calculations
- Kinetic and potential energy analysis
- Anthropometric parameter management

### 3. Muscle Model
- Hill-type muscle mechanics
- Force-length and force-velocity relationships
- Tendon mechanics with compliance
- Muscle activation optimization

### 4. Visualization System
- Stick figure animations
- Multi-frame motion plots
- Joint trajectory visualization
- Customizable styling and colors

### 5. Image Processing
- Video frame extraction
- HSV color masking with interactive tuning
- Contour detection and joint position extraction
- Motion capture preprocessing

## Extending the System

### Adding New Analysis Methods

```python
from src.core.kinematics import KinematicsAnalyzer

class CustomKinematics(KinematicsAnalyzer):
    def custom_analysis(self, positions):
        # Your custom analysis here
        return results
```

### Adding New Visualization

```python
from src.visualization.animator import BiomechanicsAnimator

class CustomAnimator(BiomechanicsAnimator):
    def create_3d_plot(self, positions):
        # Your custom 3D visualization
        return figure
```

### Custom Configuration Sections

```python
config = BiomechanicsConfig()
config.set('custom_analysis.parameter1', value1)
config.set('custom_analysis.parameter2', value2)
```

## API Reference

### Core Classes

#### BiomechanicsSystem
Main orchestrator class that coordinates all analysis components.

**Methods:**
- `load_data(data_path, start_frame, end_frame)`: Load motion data
- `analyze_kinematics()`: Perform kinematic analysis
- `analyze_dynamics()`: Perform dynamic analysis
- `analyze_muscle_forces()`: Analyze muscle forces
- `run_complete_analysis()`: Run full analysis pipeline
- `get_summary_statistics()`: Get analysis summary

#### KinematicsAnalyzer
Handles kinematic calculations.

**Methods:**
- `calculate_joint_angles(positions)`: Calculate joint angles
- `calculate_velocities(positions)`: Calculate velocities
- `calculate_accelerations(velocities)`: Calculate accelerations
- `apply_lowpass_filter(data)`: Apply filtering
- `get_range_of_motion(angles)`: Calculate ROM statistics

#### DynamicsAnalyzer
Handles dynamic analysis.

**Methods:**
- `inverse_dynamics(angles, velocities, accelerations)`: Calculate forces/torques
- `calculate_kinetic_energy(velocities, angular_velocities)`: Calculate KE
- `calculate_potential_energy(positions)`: Calculate PE
- `get_dynamics_summary(results)`: Get dynamics summary

#### MuscleModel
Implements Hill-type muscle model.

**Methods:**
- `calculate_muscle_force()`: Calculate individual muscle force
- `calculate_muscle_forces()`: Calculate all muscle forces
- `plot_muscle_characteristics()`: Plot muscle curves
- `get_muscle_parameters_summary()`: Get model parameters

### Utility Classes

#### BiomechanicsConfig
Configuration management system.

**Methods:**
- `get(key, default)`: Get configuration value
- `set(key, value)`: Set configuration value
- `load_config(file)`: Load from JSON file
- `save_config(file)`: Save to JSON file
- `validate_config()`: Validate configuration
- `update_anthropometric_data()`: Update subject data

#### DataLoader
Data loading and preprocessing utilities.

**Methods:**
- `load_positions(file_path)`: Load position data
- `save_positions(positions, file_path)`: Save position data
- `list_available_files()`: List available data files
- `get_file_info(file_path)`: Get file information
- `preprocess_data(data)`: Preprocess and clean data

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure all required packages are installed
   - Check Python path configuration
   - Verify file structure is intact

2. **Data Loading Issues**
   - Check file paths and extensions
   - Verify data format and shape
   - Ensure files are not corrupted

3. **Configuration Errors**
   - Validate configuration with `config.validate_config()`
   - Check parameter types and ranges
   - Ensure all required sections are present

4. **Visualization Issues**
   - Check matplotlib backend configuration
   - Verify display capabilities for animations
   - Ensure sufficient memory for large datasets

### Performance Optimization

1. **Large Datasets**
   - Use frame subsampling for initial analysis
   - Apply data filtering before analysis
   - Consider parallel processing for multiple files

2. **Memory Management**
   - Process data in chunks for very large files
   - Clear intermediate results when not needed
   - Use appropriate data types (float32 vs float64)

## Contributing

To contribute to this system:

1. Follow the established object-oriented design patterns
2. Use English naming conventions throughout
3. Add comprehensive docstrings to all methods
4. Include unit tests for new functionality
5. Update documentation for any API changes

## License

This project is part of academic research. Please cite appropriately if used in publications.

## Contact

For questions or support regarding this biomechanics analysis system, please contact the development team.