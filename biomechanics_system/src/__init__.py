"""
Biomechanics Analysis System
A professional object-oriented framework for biomechanical analysis of musculoskeletal systems.
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .core.biomechanics import BiomechanicsSystem
from .core.muscle_model import MuscleModel
from .core.kinematics import KinematicsAnalyzer
from .core.dynamics import DynamicsAnalyzer
from .visualization.animator import BiomechanicsAnimator
from .processing.image_processor import ImageProcessor

__all__ = [
    'BiomechanicsSystem',
    'MuscleModel', 
    'KinematicsAnalyzer',
    'DynamicsAnalyzer',
    'BiomechanicsAnimator',
    'ImageProcessor'
]