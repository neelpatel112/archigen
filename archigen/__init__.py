"""archigen - Auto architecture diagrams from Python code"""

from .graph import DependencyGraph
from .parser import scan_directory, extract_imports

__version__ = "0.1.0"
__all__ = ["DependencyGraph", "scan_directory", "extract_imports"]