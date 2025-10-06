"""
Animation module for biomechanics visualization
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from typing import Optional, List, Tuple, Dict, Any


class BiomechanicsAnimator:
    """
    Handles animation and visualization of biomechanical data
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize the animator
        
        Args:
            config: Configuration dictionary for visualization parameters
        """
        self.config = config or {}
        
        # Joint configuration
        self.joint_labels = self.config.get('joint_labels', 
            ["metatarsal", "ankle", "knee", "hip", "shoulder"])
        self.joint_colors = self.config.get('joint_colors',
            ["dodgerblue", "blue", "green", "red", "orange"])
        
        # Animation parameters
        self.animation_interval = self.config.get('animation_interval', 40)  # ms
        self.figure_size = self.config.get('figure_size', (8, 6))
        self.dpi = self.config.get('dpi', 100)
        self.line_width = self.config.get('line_width', 2)
        self.marker_size = self.config.get('marker_size', 10)
        
        # Animation objects
        self.fig = None
        self.ax = None
        self.points = []
        self.lines = []
        self.animation = None
    
    def create_stick_figure_animation(self, positions: np.ndarray, 
                                    save_path: Optional[str] = None) -> FuncAnimation:
        """
        Create stick figure animation from position data
        
        Args:
            positions: Position data array of shape (n_joints, n_frames, 2)
            save_path: Optional path to save animation
            
        Returns:
            Animation object
        """
        n_joints, n_frames, _ = positions.shape
        
        # Create figure and axis
        self.fig, self.ax = plt.subplots(figsize=self.figure_size, dpi=self.dpi)
        
        # Initialize points and lines lists
        self.points = []
        self.lines = []
        
        # Initialize points for each joint with specific colors
        for i, (label, color) in enumerate(zip(self.joint_labels[:n_joints], 
                                             self.joint_colors[:n_joints])):
            point, = self.ax.plot([], [], 'o', label=label, color=color, 
                                markersize=self.marker_size)
            self.points.append(point)
        
        # Initialize lines to connect joints (using black lines)
        for i in range(n_joints - 1):
            line, = self.ax.plot([], [], 'k-', linewidth=self.line_width)
            self.lines.append(line)
        
        # Set axis limits based on position data
        x_margin = (np.max(positions[:, :, 0]) - np.min(positions[:, :, 0])) * 0.1
        y_margin = (np.max(positions[:, :, 1]) - np.min(positions[:, :, 1])) * 0.1
        
        self.ax.set_xlim(np.min(positions[:, :, 0]) - x_margin, 
                        np.max(positions[:, :, 0]) + x_margin)
        self.ax.set_ylim(np.min(positions[:, :, 1]) - y_margin, 
                        np.max(positions[:, :, 1]) + y_margin)
        
        # Set equal aspect ratio and labels
        self.ax.set_aspect('equal')
        self.ax.set_xlabel('X Position (m)')
        self.ax.set_ylabel('Y Position (m)')
        self.ax.set_title('Biomechanical Motion Analysis')
        
        # Add legend (reversed order)
        handles, labels = self.ax.get_legend_handles_labels()
        self.ax.legend(handles[::-1], labels[::-1], loc='upper right')
        
        # Animation functions
        def init():
            """Initialize animation"""
            for point in self.points:
                point.set_data([], [])
            for line in self.lines:
                line.set_data([], [])
            return self.points + self.lines
        
        def update(frame):
            """Update animation for each frame"""
            # Update points
            for i, point in enumerate(self.points):
                if i < n_joints:
                    point.set_data(positions[i, frame, 0], positions[i, frame, 1])
            
            # Update lines connecting joints
            for i, line in enumerate(self.lines):
                if i < n_joints - 1:
                    x_data = [positions[i, frame, 0], positions[i + 1, frame, 0]]
                    y_data = [positions[i, frame, 1], positions[i + 1, frame, 1]]
                    line.set_data(x_data, y_data)
            
            return self.points + self.lines
        
        # Create animation
        self.animation = FuncAnimation(
            self.fig, update, frames=n_frames, init_func=init, 
            blit=True, interval=self.animation_interval, repeat=True
        )
        
        if save_path:
            self.animation.save(save_path, writer='pillow', fps=25)
            print(f"Animation saved to: {save_path}")
        
        return self.animation
    
    def create_multi_frame_plot(self, positions: np.ndarray, num_frames: int = 3,
                              save_path: Optional[str] = None) -> plt.Figure:
        """
        Create multi-frame plot showing motion at different time points
        
        Args:
            positions: Position data array of shape (n_joints, n_frames, 2)
            num_frames: Number of frames to display
            save_path: Optional path to save plot
            
        Returns:
            Figure object
        """
        n_joints, total_frames, _ = positions.shape
        
        # Create subplots
        fig, axes = plt.subplots(1, num_frames, figsize=(num_frames * 4, 6), 
                               sharey=True, dpi=self.dpi)
        
        if num_frames == 1:
            axes = [axes]
        
        # Determine frame indices to plot
        frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        
        # Plot each frame
        for subplot_idx, frame_idx in enumerate(frame_indices):
            ax = axes[subplot_idx]
            
            # Set axis limits with margin
            x_margin = (np.max(positions[:, :, 0]) - np.min(positions[:, :, 0])) * 0.05
            ax.set_xlim(np.min(positions[:, :, 0]) - x_margin, 
                       np.max(positions[:, :, 0]) + x_margin)
            
            # Plot points for each joint
            for joint_idx in range(n_joints):
                if joint_idx < len(self.joint_labels) and joint_idx < len(self.joint_colors):
                    ax.plot(positions[joint_idx, frame_idx, 0], 
                           positions[joint_idx, frame_idx, 1], 
                           'o', label=self.joint_labels[joint_idx], 
                           color=self.joint_colors[joint_idx], 
                           markersize=self.marker_size)
            
            # Plot lines connecting joints
            for joint_idx in range(n_joints - 1):
                x_data = [positions[joint_idx, frame_idx, 0], 
                         positions[joint_idx + 1, frame_idx, 0]]
                y_data = [positions[joint_idx, frame_idx, 1], 
                         positions[joint_idx + 1, frame_idx, 1]]
                ax.plot(x_data, y_data, 'k-', linewidth=self.line_width)
            
            # Set labels and title
            ax.set_xlabel('X Position (m)')
            if subplot_idx == 0:
                ax.set_ylabel('Y Position (m)')
            ax.set_title(f'Frame {frame_idx + 1}')
            ax.set_aspect('equal')
            ax.grid(True, alpha=0.3)
            
            # Add legend to the last subplot
            if subplot_idx == num_frames - 1:
                handles, labels = ax.get_legend_handles_labels()
                ax.legend(handles[::-1], labels[::-1], loc='upper left', 
                         bbox_to_anchor=(1, 1))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"Multi-frame plot saved to: {save_path}")
        
        return fig
    
    def create_trajectory_plot(self, positions: np.ndarray, joint_indices: Optional[List[int]] = None,
                             save_path: Optional[str] = None) -> plt.Figure:
        """
        Create trajectory plot showing paths of selected joints
        
        Args:
            positions: Position data array of shape (n_joints, n_frames, 2)
            joint_indices: List of joint indices to plot (None for all)
            save_path: Optional path to save plot
            
        Returns:
            Figure object
        """
        n_joints, n_frames, _ = positions.shape
        
        if joint_indices is None:
            joint_indices = list(range(n_joints))
        
        fig, ax = plt.subplots(figsize=self.figure_size, dpi=self.dpi)
        
        # Plot trajectories
        for joint_idx in joint_indices:
            if joint_idx < n_joints:
                color = (self.joint_colors[joint_idx] if joint_idx < len(self.joint_colors) 
                        else f'C{joint_idx}')
                label = (self.joint_labels[joint_idx] if joint_idx < len(self.joint_labels) 
                        else f'Joint {joint_idx}')
                
                ax.plot(positions[joint_idx, :, 0], positions[joint_idx, :, 1], 
                       color=color, label=label, linewidth=self.line_width, alpha=0.7)
                
                # Mark start and end points
                ax.plot(positions[joint_idx, 0, 0], positions[joint_idx, 0, 1], 
                       'o', color=color, markersize=self.marker_size, 
                       markeredgecolor='black', markeredgewidth=1)
                ax.plot(positions[joint_idx, -1, 0], positions[joint_idx, -1, 1], 
                       's', color=color, markersize=self.marker_size, 
                       markeredgecolor='black', markeredgewidth=1)
        
        ax.set_xlabel('X Position (m)')
        ax.set_ylabel('Y Position (m)')
        ax.set_title('Joint Trajectories')
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"Trajectory plot saved to: {save_path}")
        
        return fig
    
    def show_animation(self):
        """Display the animation"""
        if self.animation:
            plt.show()
        else:
            print("No animation created. Call create_stick_figure_animation first.")
    
    def save_current_frame(self, frame_number: int, positions: np.ndarray, 
                          save_path: str) -> None:
        """
        Save a specific frame as static image
        
        Args:
            frame_number: Frame number to save
            positions: Position data array
            save_path: Path to save the image
        """
        n_joints, n_frames, _ = positions.shape
        
        if frame_number >= n_frames:
            print(f"Frame {frame_number} out of range (max: {n_frames-1})")
            return
        
        fig, ax = plt.subplots(figsize=self.figure_size, dpi=self.dpi)
        
        # Plot points and lines for the specific frame
        for joint_idx in range(n_joints):
            if joint_idx < len(self.joint_labels) and joint_idx < len(self.joint_colors):
                ax.plot(positions[joint_idx, frame_number, 0], 
                       positions[joint_idx, frame_number, 1], 
                       'o', label=self.joint_labels[joint_idx], 
                       color=self.joint_colors[joint_idx], 
                       markersize=self.marker_size)
        
        for joint_idx in range(n_joints - 1):
            x_data = [positions[joint_idx, frame_number, 0], 
                     positions[joint_idx + 1, frame_number, 0]]
            y_data = [positions[joint_idx, frame_number, 1], 
                     positions[joint_idx + 1, frame_number, 1]]
            ax.plot(x_data, y_data, 'k-', linewidth=self.line_width)
        
        ax.set_xlabel('X Position (m)')
        ax.set_ylabel('Y Position (m)')
        ax.set_title(f'Frame {frame_number + 1}')
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
        plt.close(fig)
        print(f"Frame {frame_number} saved to: {save_path}")
    
    def get_animation_info(self) -> Dict[str, Any]:
        """
        Get information about the current animation
        
        Returns:
            Dictionary containing animation information
        """
        if not self.animation:
            return {'error': 'No animation created'}
        
        return {
            'interval': self.animation_interval,
            'figure_size': self.figure_size,
            'dpi': self.dpi,
            'joint_labels': self.joint_labels,
            'joint_colors': self.joint_colors,
            'num_points': len(self.points),
            'num_lines': len(self.lines)
        }