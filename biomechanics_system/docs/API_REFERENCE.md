# API Documentation

## Core Module Documentation

### BiomechanicsSystem Class

The main orchestrator class that coordinates all biomechanical analysis components.

#### Constructor
```python
BiomechanicsSystem(config: Optional[BiomechanicsConfig] = None)
```

**Parameters:**
- `config`: Configuration object containing system parameters

#### Methods

##### load_data
```python
load_data(data_path: str, start_frame: int = 0, end_frame: Optional[int] = None) -> None
```
Load motion capture data from file.

**Parameters:**
- `data_path`: Path to the motion data file
- `start_frame`: Starting frame index (default: 0)
- `end_frame`: Ending frame index (None for all frames)

##### analyze_kinematics
```python
analyze_kinematics() -> Dict[str, np.ndarray]
```
Perform kinematic analysis on loaded data.

**Returns:**
- Dictionary containing kinematic results:
  - `'angles'`: Joint angles array
  - `'velocities'`: Velocity array
  - `'accelerations'`: Acceleration array

##### analyze_dynamics
```python
analyze_dynamics() -> Dict[str, np.ndarray]
```
Perform dynamic analysis using inverse dynamics.

**Returns:**
- Dictionary containing dynamic results:
  - `'joint_forces'`: Joint forces array
  - `'joint_torques'`: Joint torques array

##### analyze_muscle_forces
```python
analyze_muscle_forces() -> Dict[str, np.ndarray]
```
Analyze muscle forces using Hill-type muscle model.

**Returns:**
- Dictionary containing muscle force results for each muscle group

##### run_complete_analysis
```python
run_complete_analysis(data_path: str, start_frame: int = 0, 
                     end_frame: Optional[int] = None) -> Dict[str, any]
```
Run complete biomechanical analysis pipeline.

**Parameters:**
- `data_path`: Path to the motion data file
- `start_frame`: Starting frame index
- `end_frame`: Ending frame index

**Returns:**
- Complete analysis results including kinematics, dynamics, and muscle data

##### get_summary_statistics
```python
get_summary_statistics() -> Dict[str, any]
```
Get summary statistics of the analysis.

**Returns:**
- Dictionary containing summary statistics

---

### KinematicsAnalyzer Class

Handles all kinematic calculations including angles, velocities, and accelerations.

#### Constructor
```python
KinematicsAnalyzer(config: Optional[dict] = None)
```

#### Methods

##### calculate_joint_angles
```python
calculate_joint_angles(positions: np.ndarray) -> np.ndarray
```
Calculate joint angles from position data.

**Parameters:**
- `positions`: Position array of shape (n_joints, n_frames, 2)

**Returns:**
- Joint angles array of shape (n_joints-2, n_frames)

##### calculate_velocities
```python
calculate_velocities(positions: np.ndarray, filter_data: bool = True) -> np.ndarray
```
Calculate velocities from position data using finite differences.

**Parameters:**
- `positions`: Position array of shape (n_joints, n_frames, 2)
- `filter_data`: Whether to apply low-pass filtering

**Returns:**
- Velocity array of shape (n_joints, n_frames, 2)

##### calculate_accelerations
```python
calculate_accelerations(velocities: np.ndarray, filter_data: bool = True) -> np.ndarray
```
Calculate accelerations from velocity data.

**Parameters:**
- `velocities`: Velocity array of shape (n_joints, n_frames, 2)
- `filter_data`: Whether to apply low-pass filtering

**Returns:**
- Acceleration array of shape (n_joints, n_frames, 2)

##### apply_lowpass_filter
```python
apply_lowpass_filter(data: np.ndarray, cutoff: Optional[float] = None, 
                    sampling_rate: Optional[float] = None) -> np.ndarray
```
Apply Butterworth low-pass filter to data.

**Parameters:**
- `data`: Input data array
- `cutoff`: Cutoff frequency in Hz (default: config value)
- `sampling_rate`: Sampling rate in Hz (default: config value)

**Returns:**
- Filtered data array

##### get_range_of_motion
```python
get_range_of_motion(angles: np.ndarray) -> dict
```
Calculate range of motion statistics for joint angles.

**Parameters:**
- `angles`: Joint angles array of shape (n_joints, n_frames)

**Returns:**
- Dictionary containing ROM statistics for each joint

---

### DynamicsAnalyzer Class

Handles dynamic analysis including forces, torques, and energy calculations.

#### Constructor
```python
DynamicsAnalyzer(config: Optional[dict] = None)
```

#### Methods

##### inverse_dynamics
```python
inverse_dynamics(joint_angles: np.ndarray, angular_velocities: np.ndarray,
                angular_accelerations: np.ndarray) -> Dict[str, np.ndarray]
```
Perform inverse dynamics analysis using Newton-Euler equations.

**Parameters:**
- `joint_angles`: Joint angles array
- `angular_velocities`: Angular velocities array
- `angular_accelerations`: Angular accelerations array

**Returns:**
- Dictionary containing forces and torques

##### calculate_kinetic_energy
```python
calculate_kinetic_energy(com_velocities: np.ndarray,
                        angular_velocities: np.ndarray) -> Dict[str, np.ndarray]
```
Calculate kinetic energy (translational and rotational).

**Parameters:**
- `com_velocities`: Center of mass velocities array
- `angular_velocities`: Angular velocities array

**Returns:**
- Dictionary containing kinetic energy components

##### calculate_potential_energy
```python
calculate_potential_energy(com_positions: np.ndarray) -> Dict[str, np.ndarray]
```
Calculate gravitational potential energy.

**Parameters:**
- `com_positions`: Center of mass positions array

**Returns:**
- Dictionary containing potential energy components

---

### MuscleModel Class

Implements Hill-type muscle mechanics for biomechanical analysis.

#### Constructor
```python
MuscleModel(config: Optional[dict] = None)
```

#### Methods

##### calculate_muscle_force
```python
calculate_muscle_force(output_force: float, activation: float,
                      total_length: float, total_velocity: float,
                      max_force: float, optimal_muscle_length: float,
                      tendon_slack_length: float, tendon_stiffness: float,
                      pennation_angle: float = 0.0) -> float
```
Calculate muscle force using Hill-type muscle model.

**Parameters:**
- `output_force`: Target output force
- `activation`: Muscle activation level (0-1)
- `total_length`: Total muscle-tendon unit length
- `total_velocity`: Total muscle-tendon unit velocity
- `max_force`: Maximum isometric force
- `optimal_muscle_length`: Optimal muscle fiber length
- `tendon_slack_length`: Tendon slack length
- `tendon_stiffness`: Tendon stiffness
- `pennation_angle`: Pennation angle in radians

**Returns:**
- Calculated muscle force

##### calculate_muscle_forces
```python
calculate_muscle_forces(joint_angles: np.ndarray,
                       angular_velocities: np.ndarray) -> Dict[str, np.ndarray]
```
Calculate muscle forces for all muscles in the model.

**Parameters:**
- `joint_angles`: Joint angles array
- `angular_velocities`: Angular velocities array

**Returns:**
- Dictionary containing muscle forces for each muscle group

##### plot_muscle_characteristics
```python
plot_muscle_characteristics(save_path: Optional[str] = None) -> plt.Figure
```
Plot muscle characteristic curves.

**Parameters:**
- `save_path`: Optional path to save the plot

**Returns:**
- Figure object

---

## Visualization Module Documentation

### BiomechanicsAnimator Class

Handles animation and visualization of biomechanical data.

#### Constructor
```python
BiomechanicsAnimator(config: Optional[dict] = None)
```

#### Methods

##### create_stick_figure_animation
```python
create_stick_figure_animation(positions: np.ndarray, 
                             save_path: Optional[str] = None) -> FuncAnimation
```
Create stick figure animation from position data.

**Parameters:**
- `positions`: Position data array of shape (n_joints, n_frames, 2)
- `save_path`: Optional path to save animation

**Returns:**
- Animation object

##### create_multi_frame_plot
```python
create_multi_frame_plot(positions: np.ndarray, num_frames: int = 3,
                       save_path: Optional[str] = None) -> plt.Figure
```
Create multi-frame plot showing motion at different time points.

**Parameters:**
- `positions`: Position data array of shape (n_joints, n_frames, 2)
- `num_frames`: Number of frames to display
- `save_path`: Optional path to save plot

**Returns:**
- Figure object

##### create_trajectory_plot
```python
create_trajectory_plot(positions: np.ndarray, joint_indices: Optional[List[int]] = None,
                      save_path: Optional[str] = None) -> plt.Figure
```
Create trajectory plot showing paths of selected joints.

**Parameters:**
- `positions`: Position data array of shape (n_joints, n_frames, 2)
- `joint_indices`: List of joint indices to plot (None for all)
- `save_path`: Optional path to save plot

**Returns:**
- Figure object

---

## Processing Module Documentation

### ImageProcessor Class

Handles image processing tasks for motion capture analysis.

#### Constructor
```python
ImageProcessor(config: Optional[dict] = None)
```

#### Methods

##### extract_frames_from_video
```python
extract_frames_from_video(video_path: str, 
                          num_frames: Optional[int] = None) -> List[np.ndarray]
```
Extract evenly distributed frames from a video.

**Parameters:**
- `video_path`: Path to the video file
- `num_frames`: Number of frames to extract (None for default)

**Returns:**
- List of extracted frames

##### apply_hsv_mask
```python
apply_hsv_mask(frame: np.ndarray, 
               lower_hsv: np.ndarray, upper_hsv: np.ndarray) -> Tuple[np.ndarray, np.ndarray]
```
Apply HSV color mask to a frame.

**Parameters:**
- `frame`: Input frame in BGR format
- `lower_hsv`: Lower HSV threshold [H, S, V]
- `upper_hsv`: Upper HSV threshold [H, S, V]

**Returns:**
- Tuple of (mask, masked_frame)

##### create_interactive_mask_tuner
```python
create_interactive_mask_tuner(frames: Optional[List[np.ndarray]] = None) -> None
```
Create interactive GUI for tuning HSV mask parameters.

**Parameters:**
- `frames`: Frames to use for tuning (None for current resized frames)

---

## Utility Module Documentation

### BiomechanicsConfig Class

Configuration management for the biomechanics analysis system.

#### Constructor
```python
BiomechanicsConfig(config_file: Optional[str] = None)
```

**Parameters:**
- `config_file`: Optional path to configuration JSON file

#### Properties

##### data
```python
@property
data -> Dict[str, Any]
```
Get data configuration section.

##### kinematics
```python
@property
kinematics -> Dict[str, Any]
```
Get kinematics configuration section.

##### dynamics
```python
@property
dynamics -> Dict[str, Any]
```
Get dynamics configuration section.

##### muscle
```python
@property
muscle -> Dict[str, Any]
```
Get muscle configuration section.

#### Methods

##### get
```python
get(key: str, default: Any = None) -> Any
```
Get configuration value using dot notation.

**Parameters:**
- `key`: Configuration key (e.g., 'kinematics.filter_cutoff')
- `default`: Default value if key not found

**Returns:**
- Configuration value

##### set
```python
set(key: str, value: Any) -> None
```
Set configuration value using dot notation.

**Parameters:**
- `key`: Configuration key (e.g., 'kinematics.filter_cutoff')
- `value`: Value to set

##### load_config
```python
load_config(config_file: str) -> None
```
Load configuration from JSON file.

**Parameters:**
- `config_file`: Path to configuration file

##### save_config
```python
save_config(config_file: str) -> None
```
Save current configuration to JSON file.

**Parameters:**
- `config_file`: Path to save configuration file

##### validate_config
```python
validate_config() -> bool
```
Validate configuration parameters.

**Returns:**
- True if configuration is valid

##### update_anthropometric_data
```python
update_anthropometric_data(subject_mass: float, subject_height: float) -> None
```
Update anthropometric data based on subject characteristics.

**Parameters:**
- `subject_mass`: Subject mass in kg
- `subject_height`: Subject height in m

---

### DataLoader Class

Handles loading and preprocessing of motion capture data.

#### Constructor
```python
DataLoader(config: Optional[dict] = None)
```

#### Methods

##### load_positions
```python
load_positions(file_path: str, start_frame: Optional[int] = None,
               end_frame: Optional[int] = None) -> np.ndarray
```
Load position data from file.

**Parameters:**
- `file_path`: Path to the position data file
- `start_frame`: Starting frame index (None to use config default)
- `end_frame`: Ending frame index (None for all frames)

**Returns:**
- Position data array of shape (n_joints, n_frames, 2)

##### save_positions
```python
save_positions(positions: np.ndarray, file_path: str) -> None
```
Save position data to file.

**Parameters:**
- `positions`: Position data array
- `file_path`: Path to save the file

##### list_available_files
```python
list_available_files(directory: Optional[str] = None) -> list
```
List available data files in the specified directory.

**Parameters:**
- `directory`: Directory to search (None for default path)

**Returns:**
- List of available data files

##### get_file_info
```python
get_file_info(file_path: str) -> dict
```
Get information about a data file.

**Parameters:**
- `file_path`: Path to the data file

**Returns:**
- Dictionary containing file information

##### validate_data_format
```python
validate_data_format(data: np.ndarray, expected_dims: int = 3) -> Tuple[bool, str]
```
Validate data format.

**Parameters:**
- `data`: Data array to validate
- `expected_dims`: Expected number of dimensions

**Returns:**
- Tuple of (is_valid, error_message)

##### preprocess_data
```python
preprocess_data(data: np.ndarray, remove_outliers: bool = True,
                fill_missing: bool = True) -> np.ndarray
```
Preprocess data by removing outliers and filling missing values.

**Parameters:**
- `data`: Input data array
- `remove_outliers`: Whether to remove outliers
- `fill_missing`: Whether to fill missing values

**Returns:**
- Preprocessed data array

---

## Error Handling

All classes implement comprehensive error handling with informative error messages. Common exceptions:

- `FileNotFoundError`: When data files cannot be found
- `ValueError`: When invalid parameters or data formats are provided
- `KeyError`: When accessing non-existent configuration keys
- `AttributeError`: When required components are not initialized

## Type Hints

The API uses comprehensive type hints for better IDE support and code clarity:

```python
from typing import Optional, Dict, List, Tuple, Any
import numpy as np
```

All public methods include detailed type annotations for parameters and return values.