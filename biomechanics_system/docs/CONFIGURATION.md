# Configuration Guide

This guide explains how to configure the Biomechanics Analysis System for your specific needs.

## Configuration Overview

The system uses a centralized configuration approach through the `BiomechanicsConfig` class. Configuration is organized into logical sections covering different aspects of the analysis.

## Configuration Sections

### 1. Data Configuration

Controls data loading and file handling:

```python
'data': {
    'default_path': 'C:\\Users\\juli1\\Bureau\\Vidéo\\traité\\',
    'sampling_rate': 80.0,      # Hz - original sampling frequency
    'start_frame': 600,         # Default starting frame for analysis
    'file_extension': '.npy'    # Expected file extension
}
```

**Parameters:**
- `default_path`: Default directory for motion capture data
- `sampling_rate`: Original sampling frequency of the data
- `start_frame`: Default frame to start analysis (useful for removing initial transients)
- `file_extension`: Expected file extension for data files

### 2. Kinematics Configuration

Controls kinematic analysis parameters:

```python
'kinematics': {
    'filter_cutoff': 6.0,       # Hz - low-pass filter cutoff frequency
    'filter_order': 5,          # Butterworth filter order
    'sampling_rate': 80.0,      # Hz - sampling rate for calculations
    'interpolation_method': 'linear'  # Interpolation method for resampling
}
```

**Parameters:**
- `filter_cutoff`: Low-pass filter cutoff frequency (typical range: 5-15 Hz)
- `filter_order`: Butterworth filter order (typical: 2-6)
- `sampling_rate`: Sampling rate for kinematic calculations
- `interpolation_method`: Method for data interpolation ('linear', 'cubic', etc.)

### 3. Dynamics Configuration

Controls dynamic analysis and anthropometric parameters:

```python
'dynamics': {
    'gravity': 9.81,            # m/s² - gravitational acceleration
    'segment_masses': {         # kg - segment masses
        'foot': 2.685,
        'shank': 6.775,
        'thigh': 23.04
    },
    'moments_of_inertia': {     # kg⋅m² - moments of inertia about CoM
        'foot': 0.0393,
        'shank': 0.1221,
        'thigh': 1.095
    },
    'segment_lengths': {        # m - segment lengths
        'foot': 0.13,
        'shank': 0.43,
        'thigh': 0.42
    },
    'center_of_mass_ratios': {  # Ratio from proximal end
        'foot': 0.6,
        'shank': 0.6,
        'thigh': 0.6
    },
    'foot_length': 0.13,        # m - foot length
    'foot_height': 0.06         # m - foot height
}
```

**Anthropometric Parameters:**
Based on Winter (2009) biomechanics data. Adjust for different populations or individuals.

### 4. Muscle Configuration

Controls muscle modeling parameters:

```python
'muscle': {
    'tendon_stiffness': {       # N/m - tendon stiffness values
        'achilles': 180e3,
        'patellar': 569e3
    },
    'tendon_slack_lengths': {   # m - tendon slack lengths
        'achilles': 0.27,
        'patellar': 0.09
    },
    'muscle_insertions': {      # m - muscle insertion distances
        'calf_muscles': 0.43,
        'quadriceps': 0.42
    },
    'lever_arms': {             # m - moment arms
        'ankle': 0.054,
        'knee': 0.06
    },
    'default_max_force': 1000.0,        # N - default maximum force
    'default_optimal_length': 0.1,      # m - default optimal length
    'default_tendon_slack': 0.2,        # m - default tendon slack
    'default_tendon_stiffness': 50e3,   # N/m - default stiffness
    'default_pennation_angle': 0.0      # rad - default pennation angle
}
```

### 5. Visualization Configuration

Controls visualization and animation parameters:

```python
'visualization': {
    'joint_labels': ["metatarsal", "ankle", "knee", "hip", "shoulder"],
    'joint_colors': ["dodgerblue", "blue", "green", "red", "orange"],
    'animation_interval': 40,   # ms - animation frame interval
    'figure_size': (8, 6),      # Figure size in inches
    'dpi': 300,                 # Resolution for saved figures
    'line_width': 2,            # Line width for plots
    'marker_size': 10           # Marker size for joint points
}
```

### 6. Processing Configuration

Controls image processing parameters:

```python
'processing': {
    'mask_parameters': {
        'num_frames': 45,           # Number of frames to extract from video
        'resize_dimensions': (400, 700)  # Resize dimensions for processing
    },
    'hsv_ranges': {
        'default_lower': [0, 0, 0],     # Default HSV lower threshold
        'default_upper': [179, 255, 255] # Default HSV upper threshold
    }
}
```

## Using Configuration

### Basic Usage

```python
from src.utils.config import BiomechanicsConfig

# Create default configuration
config = BiomechanicsConfig()

# Access configuration values
sampling_rate = config.get('kinematics.sampling_rate')
gravity = config.get('dynamics.gravity')

# Modify configuration values
config.set('kinematics.filter_cutoff', 8.0)
config.set('dynamics.gravity', 9.81)
```

### Loading from File

```python
# Load configuration from JSON file
config = BiomechanicsConfig('my_config.json')

# Or load after creation
config = BiomechanicsConfig()
config.load_config('my_config.json')
```

### Saving Configuration

```python
# Save current configuration
config.save_config('my_config.json')
```

### Creating Custom Configurations

```python
# Create configuration for specific subject
config = BiomechanicsConfig()

# Update anthropometric data
config.update_anthropometric_data(
    subject_mass=70.0,    # kg
    subject_height=1.75   # m
)

# Customize analysis parameters
config.set('kinematics.filter_cutoff', 10.0)  # Higher cutoff for faster movements
config.set('data.start_frame', 100)           # Start later in recording

# Save subject-specific configuration
config.save_config('subject_001_config.json')
```

## Subject-Specific Customization

### Anthropometric Scaling

The system can automatically scale anthropometric parameters based on subject characteristics:

```python
config = BiomechanicsConfig()

# Update for specific subject
config.update_anthropometric_data(
    subject_mass=85.0,    # kg - subject mass
    subject_height=1.80   # m - subject height
)

# This automatically updates:
# - Segment masses (using percentage of body mass)
# - Segment lengths (using percentage of height)
# - Moments of inertia (calculated from mass and length)
```

### Custom Muscle Parameters

For specific muscle studies or different populations:

```python
# Update muscle parameters
config.set('muscle.tendon_stiffness.achilles', 200e3)  # Stiffer tendon
config.set('muscle.default_max_force', 1500.0)         # Stronger muscles

# Add new muscle groups
config.set('muscle.custom_muscle.max_force', 800.0)
config.set('muscle.custom_muscle.optimal_length', 0.12)
```

### Analysis-Specific Settings

For different types of movement analysis:

```python
# Walking analysis
config.set('kinematics.filter_cutoff', 6.0)    # Standard cutoff
config.set('data.start_frame', 500)            # Remove transients

# Running analysis  
config.set('kinematics.filter_cutoff', 12.0)   # Higher cutoff for faster movements
config.set('data.start_frame', 200)            # Different transient period

# Jumping analysis
config.set('kinematics.filter_cutoff', 20.0)   # Even higher for explosive movements
config.set('dynamics.gravity', 9.81)           # Ensure accurate gravity
```

## Validation and Error Checking

### Configuration Validation

```python
config = BiomechanicsConfig()

# Validate configuration
if config.validate_config():
    print("Configuration is valid")
else:
    print("Configuration has errors")
```

### Parameter Range Checking

The system validates common parameter ranges:

- Filter cutoff: Must be positive and less than Nyquist frequency
- Sampling rate: Must be positive
- Masses and lengths: Must be positive
- Gravity: Should be around 9.81 m/s²

### Custom Validation

Add custom validation for your parameters:

```python
def validate_custom_config(config):
    """Custom validation function"""
    
    # Check filter parameters
    cutoff = config.get('kinematics.filter_cutoff')
    sampling_rate = config.get('kinematics.sampling_rate')
    
    if cutoff >= sampling_rate / 2:
        print("Warning: Filter cutoff too high (exceeds Nyquist frequency)")
        return False
    
    # Check anthropometric reasonableness
    foot_mass = config.get('dynamics.segment_masses.foot')
    total_estimated_mass = foot_mass * 20  # Rough estimate
    
    if total_estimated_mass < 40 or total_estimated_mass > 150:
        print("Warning: Anthropometric parameters seem unrealistic")
        
    return True

# Use custom validation
if validate_custom_config(config):
    print("Custom validation passed")
```

## Configuration Templates

### Template for Different Populations

#### Adult Male (Default)
```json
{
  "dynamics": {
    "segment_masses": {
      "foot": 2.685,
      "shank": 6.775,
      "thigh": 23.04
    },
    "segment_lengths": {
      "foot": 0.13,
      "shank": 0.43,
      "thigh": 0.42
    }
  }
}
```

#### Adult Female
```json
{
  "dynamics": {
    "segment_masses": {
      "foot": 2.1,
      "shank": 5.4,
      "thigh": 18.5
    },
    "segment_lengths": {
      "foot": 0.12,
      "shank": 0.40,
      "thigh": 0.39
    }
  }
}
```

#### Adolescent
```json
{
  "dynamics": {
    "segment_masses": {
      "foot": 1.8,
      "shank": 4.2,
      "thigh": 14.2
    },
    "segment_lengths": {
      "foot": 0.11,
      "shank": 0.36,
      "thigh": 0.35
    }
  }
}
```

### Activity-Specific Templates

#### Walking Analysis
```json
{
  "kinematics": {
    "filter_cutoff": 6.0,
    "sampling_rate": 80.0
  },
  "data": {
    "start_frame": 600
  }
}
```

#### Running Analysis
```json
{
  "kinematics": {
    "filter_cutoff": 12.0,
    "sampling_rate": 120.0
  },
  "data": {
    "start_frame": 300
  }
}
```

#### Jumping Analysis
```json
{
  "kinematics": {
    "filter_cutoff": 20.0,
    "sampling_rate": 200.0
  },
  "data": {
    "start_frame": 100
  }
}
```

## Best Practices

### 1. Version Control Configuration Files
Keep configuration files under version control to track analysis parameters.

### 2. Document Configuration Changes
Add comments to JSON files explaining parameter choices:

```json
{
  "_comment": "Configuration for Subject 001 - tall athlete",
  "dynamics": {
    "_comment": "Scaled for 1.95m height, 90kg mass",
    "segment_masses": {
      "foot": 3.2,
      "shank": 8.1,
      "thigh": 27.5
    }
  }
}
```

### 3. Validate Before Analysis
Always validate configuration before running analysis:

```python
config = BiomechanicsConfig('my_config.json')
if not config.validate_config():
    print("Fix configuration errors before proceeding")
    exit(1)
```

### 4. Use Meaningful File Names
Use descriptive names for configuration files:
- `subject_001_walking.json`
- `elderly_population_config.json`
- `high_speed_analysis.json`

### 5. Test Parameter Sensitivity
Test how sensitive your results are to key parameters:

```python
# Test different filter cutoffs
cutoffs = [4.0, 6.0, 8.0, 10.0]
for cutoff in cutoffs:
    config.set('kinematics.filter_cutoff', cutoff)
    # Run analysis and compare results
```

## Troubleshooting Configuration Issues

### Common Problems

1. **Filter Parameters**
   - Cutoff too high: Reduces Nyquist frequency
   - Cutoff too low: Over-smooths data
   - Solution: Use 6-15 Hz for typical human movement

2. **Anthropometric Parameters**
   - Unrealistic masses or lengths
   - Solution: Use validated scaling equations

3. **File Paths**
   - Incorrect path separators on different OS
   - Solution: Use forward slashes or `Path` objects

4. **Data Types**
   - Integer vs. float confusion
   - Solution: Be explicit about data types in JSON

### Debugging Configuration

```python
# Print current configuration
print(config)

# Check specific values
print(f"Filter cutoff: {config.get('kinematics.filter_cutoff')}")
print(f"Data path: {config.get('data.default_path')}")

# Validate and get error details
is_valid = config.validate_config()
if not is_valid:
    # Check validation details
    pass
```

This configuration system provides flexibility while maintaining consistency across analyses. Use it to customize the system for your specific research needs while following biomechanical best practices.