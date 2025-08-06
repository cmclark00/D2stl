#!/usr/bin/env python3
"""
Create ASCII STL from the current character data
"""

import sys
sys.path.append('.')

from stl_validator import ImprovedSTLExporter
from geometry_extractor import GeometryProcessor

# Create a simple ASCII STL for testing
exporter = ImprovedSTLExporter()
processor = GeometryProcessor()

# Create basic character geometry  
base_mesh = processor.create_character_base(0, 0, 0)  # Human, Male, Titan

# Export as ASCII STL
success = exporter.export_ascii_stl(base_mesh["vertices"], base_mesh["faces"], "test_character_ascii.stl")

if success:
    print("ASCII STL created successfully: test_character_ascii.stl")
else:
    print("Failed to create ASCII STL")