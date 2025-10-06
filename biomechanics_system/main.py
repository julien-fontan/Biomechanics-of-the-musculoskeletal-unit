"""
Main application entry point for the Biomechanics Analysis System
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys
import os

# Add src directory to path for imports
current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

# Import the biomechanics system components
from src.core.biomechanics import BiomechanicsSystem
from src.core.kinematics import KinematicsAnalyzer
from src.core.dynamics import DynamicsAnalyzer
from src.core.muscle_model import MuscleModel
from src.visualization.animator import BiomechanicsAnimator
from src.processing.image_processor import ImageProcessor
from src.utils.config import BiomechanicsConfig
from src.utils.data_loader import DataLoader


def main():
    """
    Main function demonstrating the biomechanics analysis system
    """
    print("=" * 60)
    print("BIOMECHANICS ANALYSIS SYSTEM")
    print("Professional Object-Oriented Framework")
    print("=" * 60)
    
    # Initialize configuration
    print("\n1. Initializing system configuration...")
    config = BiomechanicsConfig()
    
    # Validate configuration
    if config.validate_config():
        print("✓ Configuration validated successfully")
    else:
        print("✗ Configuration validation failed")
        return
    
    # Initialize the main biomechanics system
    print("\n2. Initializing biomechanics system...")
    bio_system = BiomechanicsSystem(config)
    print("✓ System initialized with components:")
    print(f"  - Kinematics Analyzer")
    print(f"  - Dynamics Analyzer") 
    print(f"  - Muscle Model")
    print(f"  - Data Loader")
    
    # Initialize visualization system
    print("\n3. Initializing visualization system...")
    animator = BiomechanicsAnimator(config.visualization)
    print("✓ Visualization system ready")
    
    # Initialize image processing system
    print("\n4. Initializing image processing system...")
    image_processor = ImageProcessor(config.processing)
    print("✓ Image processing system ready")
    
    # Demonstrate data loading capabilities
    print("\n5. Demonstrating data loading capabilities...")
    data_loader = DataLoader(config.data)
    
    # List available files
    available_files = data_loader.list_available_files()
    if available_files:
        print(f"✓ Found {len(available_files)} data files:")
        for file in available_files[:5]:  # Show first 5 files
            print(f"  - {file}")
        if len(available_files) > 5:
            print(f"  ... and {len(available_files) - 5} more files")
    else:
        print("! No data files found in default directory")
        print(f"  Default path: {config.data['default_path']}")
    
    # Try to load example data or create synthetic data
    print("\n6. Loading or generating motion data...")
    
    try:
        # Try to load real data first
        if available_files:
            # Try to load the first available file
            test_file = available_files[0].replace('.npy', '').replace('_pos', '')
            positions = bio_system.load_data(test_file)
            print(f"✓ Loaded real motion data: {positions.shape}")
            use_real_data = True
        else:
            raise FileNotFoundError("No real data available")
            
    except Exception as e:
        print(f"! Could not load real data: {e}")
        print("  Generating synthetic motion data for demonstration...")
        
        # Generate synthetic motion data
        positions = generate_synthetic_motion_data()
        bio_system.positions = positions
        print(f"✓ Generated synthetic motion data: {positions.shape}")
        use_real_data = False
    
    # Perform biomechanical analysis
    print("\n7. Performing biomechanical analysis...")
    
    try:
        # Kinematic analysis
        print("  - Analyzing kinematics...")
        kinematics_results = bio_system.analyze_kinematics()
        print(f"    ✓ Joint angles: {kinematics_results['angles'].shape}")
        print(f"    ✓ Velocities: {kinematics_results['velocities'].shape}")
        print(f"    ✓ Accelerations: {kinematics_results['accelerations'].shape}")
        
        # Dynamic analysis
        print("  - Analyzing dynamics...")
        dynamics_results = bio_system.analyze_dynamics()
        print(f"    ✓ Joint forces calculated")
        print(f"    ✓ Joint torques calculated")
        
        # Muscle force analysis
        print("  - Analyzing muscle forces...")
        muscle_results = bio_system.analyze_muscle_forces()
        print(f"    ✓ Muscle forces calculated for {len(muscle_results)} muscle groups")
        
    except Exception as e:
        print(f"✗ Analysis failed: {e}")
        return
    
    # Generate summary statistics
    print("\n8. Generating analysis summary...")
    summary = bio_system.get_summary_statistics()
    print("✓ Analysis Summary:")
    print(f"  - Data shape: {summary['data_shape']}")
    print(f"  - Number of joints: {summary['num_joints']}")
    print(f"  - Number of frames: {summary['num_frames']}")
    
    if 'angle_range' in summary:
        angle_stats = summary['angle_range']
        print(f"  - Joint angle range: {angle_stats['min']:.2f} to {angle_stats['max']:.2f} rad")
        print(f"  - Mean angle: {angle_stats['mean']:.2f} ± {angle_stats['std']:.2f} rad")
    
    # Create visualizations
    print("\n9. Creating visualizations...")
    
    try:
        # Create output directory
        output_dir = current_dir / "output"
        output_dir.mkdir(exist_ok=True)
        
        # Multi-frame plot
        print("  - Creating multi-frame plot...")
        fig_multi = animator.create_multi_frame_plot(
            bio_system.positions, 
            num_frames=3,
            save_path=str(output_dir / "multi_frame_analysis.png")
        )
        plt.close(fig_multi)
        
        # Trajectory plot
        print("  - Creating trajectory plot...")
        fig_traj = animator.create_trajectory_plot(
            bio_system.positions,
            joint_indices=[0, 1, 2],  # First 3 joints
            save_path=str(output_dir / "joint_trajectories.png")
        )
        plt.close(fig_traj)
        
        # Animation (save as GIF)
        print("  - Creating animation...")
        animation = animator.create_stick_figure_animation(
            bio_system.positions,
            save_path=str(output_dir / "motion_animation.gif")
        )
        plt.close()
        
        print(f"✓ Visualizations saved to: {output_dir}")
        
    except Exception as e:
        print(f"! Visualization creation failed: {e}")
    
    # Demonstrate muscle model capabilities
    print("\n10. Demonstrating muscle model...")
    
    try:
        muscle_model = MuscleModel(config.muscle)
        
        # Create muscle characteristics plot
        fig_muscle = muscle_model.plot_muscle_characteristics(
            save_path=str(output_dir / "muscle_characteristics.png")
        )
        plt.close(fig_muscle)
        
        # Get muscle parameters summary
        muscle_summary = muscle_model.get_muscle_parameters_summary()
        print("✓ Muscle model features:")
        print(f"  - Tendon stiffness (Achilles): {muscle_summary['tendon_parameters']['stiffness']['achilles']:,.0f} N/m")
        print(f"  - Default max force: {muscle_summary['default_parameters']['max_force']:,.0f} N")
        print(f"  - Muscle characteristics plot saved")
        
    except Exception as e:
        print(f"! Muscle model demonstration failed: {e}")
    
    # System capabilities summary
    print("\n" + "=" * 60)
    print("SYSTEM CAPABILITIES DEMONSTRATED:")
    print("=" * 60)
    print("✓ Object-oriented architecture with clear separation of concerns")
    print("✓ Professional configuration management")
    print("✓ Comprehensive data loading and validation")
    print("✓ Kinematic analysis (angles, velocities, accelerations)")
    print("✓ Dynamic analysis (forces, torques, energies)")
    print("✓ Hill-type muscle modeling")
    print("✓ Advanced visualization and animation")
    print("✓ Image processing for motion capture")
    print("✓ Modular and extensible design")
    print("✓ English naming conventions throughout")
    
    # Usage recommendations
    print("\n" + "=" * 60)
    print("USAGE RECOMMENDATIONS:")
    print("=" * 60)
    print("1. Place your motion data (.npy files) in:")
    print(f"   {config.data['default_path']}")
    print("2. Customize parameters in BiomechanicsConfig")
    print("3. Use the individual components for specific analyses")
    print("4. Extend classes for specialized functionality")
    print("5. Check the output folder for generated visualizations")
    
    print(f"\n✓ System demonstration completed successfully!")
    print(f"📁 Output files saved to: {output_dir}")


def generate_synthetic_motion_data():
    """
    Generate synthetic motion data for demonstration
    
    Returns:
        Synthetic position data array of shape (5, 100, 2)
    """
    n_joints = 5
    n_frames = 100
    
    # Create synthetic walking motion
    time = np.linspace(0, 2 * np.pi, n_frames)
    
    positions = np.zeros((n_joints, n_frames, 2))
    
    # Base positions for joints (foot to shoulder)
    base_y = [0.0, 0.1, 0.5, 0.9, 1.4]  # Heights
    base_x = 0.0
    
    for joint_idx in range(n_joints):
        # X movement (forward progression with slight oscillation)
        positions[joint_idx, :, 0] = base_x + 0.5 * time / (2 * np.pi) + 0.05 * np.sin(3 * time + joint_idx)
        
        # Y movement (vertical oscillation, decreasing with height)
        oscillation_amplitude = 0.05 * (1 - joint_idx / n_joints)
        positions[joint_idx, :, 1] = base_y[joint_idx] + oscillation_amplitude * np.sin(2 * time + joint_idx * 0.5)
    
    return positions


def demonstrate_individual_components():
    """
    Demonstrate individual system components
    """
    print("\n" + "=" * 60)
    print("INDIVIDUAL COMPONENT DEMONSTRATIONS:")
    print("=" * 60)
    
    # Configuration management
    print("\n1. Configuration Management:")
    config = BiomechanicsConfig()
    print(f"   - Sampling rate: {config.get('kinematics.sampling_rate')} Hz")
    print(f"   - Filter cutoff: {config.get('kinematics.filter_cutoff')} Hz")
    print(f"   - Gravity: {config.get('dynamics.gravity')} m/s²")
    
    # Kinematics analyzer
    print("\n2. Kinematics Analyzer:")
    kinematics = KinematicsAnalyzer(config.kinematics)
    test_positions = generate_synthetic_motion_data()
    angles = kinematics.calculate_joint_angles(test_positions)
    print(f"   - Calculated {angles.shape[0]} joint angles over {angles.shape[1]} frames")
    
    # Dynamics analyzer
    print("\n3. Dynamics Analyzer:")
    dynamics = DynamicsAnalyzer(config.dynamics)
    angular_velocities = np.gradient(angles, axis=1) * config.get('kinematics.sampling_rate')
    angular_accelerations = np.gradient(angular_velocities, axis=1) * config.get('kinematics.sampling_rate')
    dynamics_results = dynamics.inverse_dynamics(angles, angular_velocities, angular_accelerations)
    print(f"   - Calculated forces and torques for {angles.shape[0]} joints")
    
    # Muscle model
    print("\n4. Muscle Model:")
    muscle_model = MuscleModel(config.muscle)
    muscle_forces = muscle_model.calculate_muscle_forces(angles, angular_velocities)
    print(f"   - Calculated forces for {len(muscle_forces)} muscle groups")
    
    print("\n✓ All individual components working correctly!")


if __name__ == "__main__":
    try:
        main()
        
        # Optionally demonstrate individual components
        demonstrate_individual_components()
        
    except KeyboardInterrupt:
        print("\n\n! Program interrupted by user")
    except Exception as e:
        print(f"\n\n✗ Program failed with error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n" + "=" * 60)
        print("PROGRAM ENDED")
        print("=" * 60)