"""
Image processing module for motion capture analysis
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict, Any
from tkinter import Tk, Scale, HORIZONTAL, Label, Frame
import threading


class ImageProcessor:
    """
    Handles image processing tasks for motion capture analysis
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize the image processor
        
        Args:
            config: Configuration dictionary for image processing parameters
        """
        self.config = config or {}
        
        # Processing parameters
        self.num_frames = self.config.get('num_frames', 45)
        self.resize_dimensions = self.config.get('resize_dimensions', (400, 700))
        
        # HSV color range parameters
        self.default_hsv_lower = np.array(self.config.get('default_lower', [0, 0, 0]))
        self.default_hsv_upper = np.array(self.config.get('default_upper', [179, 255, 255]))
        
        # Current processing state
        self.current_video_path = None
        self.extracted_frames = []
        self.resized_frames = []
        self.current_mask_params = {
            'h_min': 0, 's_min': 0, 'v_min': 0,
            'h_max': 179, 's_max': 255, 'v_max': 255
        }
    
    def extract_frames_from_video(self, video_path: str, 
                                num_frames: Optional[int] = None) -> List[np.ndarray]:
        """
        Extract evenly distributed frames from a video
        
        Args:
            video_path: Path to the video file
            num_frames: Number of frames to extract (None for default)
            
        Returns:
            List of extracted frames
        """
        num_frames = num_frames or self.num_frames
        self.current_video_path = video_path
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        # Get total number of frames
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        print(f"Video has {total_frames} total frames")
        
        # Calculate frame indices to extract (evenly distributed)
        frame_indices = [i * total_frames // (num_frames + 1) for i in range(1, num_frames + 1)]
        
        # Extract frames
        frames = []
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                frames.append(frame)
            else:
                print(f"Could not read frame at index {idx}")
        
        cap.release()
        
        self.extracted_frames = frames
        print(f"Extracted {len(frames)} frames from video")
        
        return frames
    
    def resize_frames(self, frames: Optional[List[np.ndarray]] = None,
                     dimensions: Optional[Tuple[int, int]] = None) -> List[np.ndarray]:
        """
        Resize frames for display and processing
        
        Args:
            frames: List of frames to resize (None for current extracted frames)
            dimensions: Target dimensions (width, height)
            
        Returns:
            List of resized frames
        """
        frames = frames or self.extracted_frames
        dimensions = dimensions or self.resize_dimensions
        
        if not frames:
            raise ValueError("No frames to resize")
        
        resized_frames = []
        for frame in frames:
            resized_frame = cv2.resize(frame, dimensions)
            resized_frames.append(resized_frame)
        
        self.resized_frames = resized_frames
        return resized_frames
    
    def apply_hsv_mask(self, frame: np.ndarray, 
                      lower_hsv: np.ndarray, upper_hsv: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Apply HSV color mask to a frame
        
        Args:
            frame: Input frame in BGR format
            lower_hsv: Lower HSV threshold [H, S, V]
            upper_hsv: Upper HSV threshold [H, S, V]
            
        Returns:
            Tuple of (mask, masked_frame)
        """
        # Convert BGR to HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create mask
        mask = cv2.inRange(hsv, lower_hsv, upper_hsv)
        
        # Apply mask to original frame
        masked_frame = cv2.bitwise_and(frame, frame, mask=mask)
        
        return mask, masked_frame
    
    def create_interactive_mask_tuner(self, frames: Optional[List[np.ndarray]] = None) -> None:
        """
        Create interactive GUI for tuning HSV mask parameters
        
        Args:
            frames: Frames to use for tuning (None for current resized frames)
        """
        frames = frames or self.resized_frames
        
        if not frames:
            print("No frames available for mask tuning")
            return
        
        # Create Tkinter window
        root = Tk()
        root.title("HSV Mask Tuner")
        root.geometry("400x300")
        
        # Create sliders for HSV parameters
        def create_slider(parent, label, from_val, to_val, initial_val, row):
            Label(parent, text=label).grid(row=row, column=0, sticky='w', padx=5)
            slider = Scale(parent, from_=from_val, to=to_val, orient=HORIZONTAL, 
                          length=200, command=lambda val: self.update_mask())
            slider.set(initial_val)
            slider.grid(row=row, column=1, padx=5, pady=2)
            return slider
        
        # Create main frame
        main_frame = Frame(root)
        main_frame.pack(padx=10, pady=10)
        
        # Create sliders
        self.h_min_slider = create_slider(main_frame, "H Min", 0, 179, 0, 0)
        self.s_min_slider = create_slider(main_frame, "S Min", 0, 255, 0, 1)
        self.v_min_slider = create_slider(main_frame, "V Min", 0, 255, 0, 2)
        self.h_max_slider = create_slider(main_frame, "H Max", 0, 179, 179, 3)
        self.s_max_slider = create_slider(main_frame, "S Max", 0, 255, 255, 4)
        self.v_max_slider = create_slider(main_frame, "V Max", 0, 255, 255, 5)
        
        # Store frames for updating
        self.tuning_frames = frames
        
        # Initial mask update
        self.update_mask()
        
        # Start GUI
        root.mainloop()
    
    def update_mask(self) -> None:
        """Update mask based on current slider values"""
        try:
            # Get current slider values
            h_min = self.h_min_slider.get()
            s_min = self.s_min_slider.get()
            v_min = self.v_min_slider.get()
            h_max = self.h_max_slider.get()
            s_max = self.s_max_slider.get()
            v_max = self.v_max_slider.get()
            
            # Update current parameters
            self.current_mask_params = {
                'h_min': h_min, 's_min': s_min, 'v_min': v_min,
                'h_max': h_max, 's_max': s_max, 'v_max': v_max
            }
            
            # Create HSV thresholds
            lower = np.array([h_min, s_min, v_min])
            upper = np.array([h_max, s_max, v_max])
            
            # Apply mask to all tuning frames and display
            for i, frame in enumerate(self.tuning_frames):
                mask, result = self.apply_hsv_mask(frame, lower, upper)
                cv2.imshow(f'Masked Image {i + 1}', result)
            
            cv2.waitKey(1)  # Small delay to update display
            
        except Exception as e:
            print(f"Error updating mask: {e}")
    
    def process_frames_with_mask(self, frames: Optional[List[np.ndarray]] = None,
                               lower_hsv: Optional[np.ndarray] = None,
                               upper_hsv: Optional[np.ndarray] = None) -> List[Tuple[np.ndarray, np.ndarray]]:
        """
        Process multiple frames with HSV mask
        
        Args:
            frames: Frames to process (None for current resized frames)
            lower_hsv: Lower HSV threshold (None for current tuning parameters)
            upper_hsv: Upper HSV threshold (None for current tuning parameters)
            
        Returns:
            List of (mask, masked_frame) tuples
        """
        frames = frames or self.resized_frames
        
        if not frames:
            raise ValueError("No frames to process")
        
        # Use current tuning parameters if not specified
        if lower_hsv is None or upper_hsv is None:
            params = self.current_mask_params
            lower_hsv = np.array([params['h_min'], params['s_min'], params['v_min']])
            upper_hsv = np.array([params['h_max'], params['s_max'], params['v_max']])
        
        results = []
        for frame in frames:
            mask, masked_frame = self.apply_hsv_mask(frame, lower_hsv, upper_hsv)
            results.append((mask, masked_frame))
        
        return results
    
    def detect_contours(self, mask: np.ndarray, 
                       min_area: float = 100.0) -> List[np.ndarray]:
        """
        Detect contours in a binary mask
        
        Args:
            mask: Binary mask image
            min_area: Minimum contour area to keep
            
        Returns:
            List of contour arrays
        """
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours by area
        filtered_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area >= min_area:
                filtered_contours.append(contour)
        
        return filtered_contours
    
    def extract_joint_positions(self, masked_frames: List[np.ndarray],
                              expected_joints: int = 5) -> np.ndarray:
        """
        Extract joint positions from masked frames
        
        This is a simplified implementation - in practice, this would use
        more sophisticated computer vision techniques
        
        Args:
            masked_frames: List of masked frame images
            expected_joints: Expected number of joints to detect
            
        Returns:
            Position array of shape (n_joints, n_frames, 2)
        """
        n_frames = len(masked_frames)
        positions = np.zeros((expected_joints, n_frames, 2))
        
        for frame_idx, frame in enumerate(masked_frames):
            # Convert to grayscale for processing
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Find contours
            contours = self.detect_contours(gray)
            
            # Sort contours by area (largest first)
            contours = sorted(contours, key=cv2.contourArea, reverse=True)
            
            # Extract centroid positions for the largest contours
            for joint_idx in range(min(expected_joints, len(contours))):
                # Calculate contour centroid
                M = cv2.moments(contours[joint_idx])
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    positions[joint_idx, frame_idx, :] = [cx, cy]
                else:
                    # If centroid calculation fails, use previous frame or zero
                    if frame_idx > 0:
                        positions[joint_idx, frame_idx, :] = positions[joint_idx, frame_idx-1, :]
        
        return positions
    
    def save_processed_frames(self, frames: List[np.ndarray], 
                            output_directory: str, prefix: str = "frame") -> None:
        """
        Save processed frames to directory
        
        Args:
            frames: Frames to save
            output_directory: Output directory path
            prefix: Filename prefix
        """
        import os
        os.makedirs(output_directory, exist_ok=True)
        
        for i, frame in enumerate(frames):
            filename = f"{prefix}_{i+1:03d}.png"
            filepath = os.path.join(output_directory, filename)
            cv2.imwrite(filepath, frame)
        
        print(f"Saved {len(frames)} frames to {output_directory}")
    
    def get_processing_summary(self) -> Dict[str, Any]:
        """
        Get summary of current processing state
        
        Returns:
            Dictionary containing processing information
        """
        return {
            'video_path': self.current_video_path,
            'num_extracted_frames': len(self.extracted_frames),
            'num_resized_frames': len(self.resized_frames),
            'resize_dimensions': self.resize_dimensions,
            'current_mask_params': self.current_mask_params,
            'config': self.config
        }
    
    def cleanup(self) -> None:
        """Clean up OpenCV windows and resources"""
        cv2.destroyAllWindows()