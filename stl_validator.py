#!/usr/bin/env python3
"""
STL Validator and Fixer
Validates STL files and fixes common issues
"""

import numpy as np
from typing import List, Tuple, Dict, Any
import struct

class STLValidator:
    """Validate and fix STL geometry"""
    
    def __init__(self):
        pass
    
    def validate_geometry(self, vertices: List[List[float]], faces: List[List[int]]) -> Tuple[bool, List[str]]:
        """Validate mesh geometry and return issues"""
        issues = []
        
        # Check vertices
        if not vertices:
            issues.append("No vertices found")
            return False, issues
        
        if not faces:
            issues.append("No faces found")
            return False, issues
        
        # Check vertex format
        for i, vertex in enumerate(vertices):
            if len(vertex) != 3:
                issues.append(f"Vertex {i} has {len(vertex)} coordinates (expected 3)")
            
            # Check for NaN or infinite values
            for j, coord in enumerate(vertex):
                if not isinstance(coord, (int, float)):
                    issues.append(f"Vertex {i}[{j}] is not numeric: {coord}")
                elif np.isnan(coord) or np.isinf(coord):
                    issues.append(f"Vertex {i}[{j}] is NaN or infinite: {coord}")
        
        # Check face format and indices
        for i, face in enumerate(faces):
            if len(face) < 3:
                issues.append(f"Face {i} has {len(face)} vertices (minimum 3 required)")
            
            for j, vertex_idx in enumerate(face):
                if not isinstance(vertex_idx, int):
                    issues.append(f"Face {i}[{j}] index is not integer: {vertex_idx}")
                elif vertex_idx < 0 or vertex_idx >= len(vertices):
                    issues.append(f"Face {i}[{j}] index {vertex_idx} out of range (0-{len(vertices)-1})")
        
        # Check for degenerate triangles
        degenerate_count = 0
        for i, face in enumerate(faces):
            if len(face) >= 3:
                # Check if all indices are valid
                if all(0 <= idx < len(vertices) for idx in face[:3]):
                    v0 = np.array(vertices[face[0]])
                    v1 = np.array(vertices[face[1]])
                    v2 = np.array(vertices[face[2]])
                    
                    # Check for duplicate vertices in face
                    if face[0] == face[1] or face[1] == face[2] or face[0] == face[2]:
                        degenerate_count += 1
                    else:
                        # Check triangle area
                        cross = np.cross(v1 - v0, v2 - v0)
                        area = np.linalg.norm(cross) / 2
                        if area < 1e-12:
                            degenerate_count += 1
        
        if degenerate_count > 0:
            issues.append(f"Found {degenerate_count} degenerate triangles")
        
        return len(issues) == 0, issues
    
    def fix_geometry(self, vertices: List[List[float]], faces: List[List[int]]) -> Tuple[List[List[float]], List[List[int]]]:
        """Fix common geometry issues"""
        print("Fixing geometry issues...")
        
        # Convert to numpy for easier processing
        verts_array = np.array(vertices, dtype=np.float64)
        
        # Replace NaN/infinite values with zero
        verts_array = np.nan_to_num(verts_array, nan=0.0, posinf=1.0, neginf=-1.0)
        
        # Remove invalid faces
        valid_faces = []
        for face in faces:
            if len(face) >= 3:
                # Check indices are valid
                if all(isinstance(idx, int) and 0 <= idx < len(verts_array) for idx in face[:3]):
                    # Check not degenerate
                    if face[0] != face[1] and face[1] != face[2] and face[0] != face[2]:
                        v0 = verts_array[face[0]]
                        v1 = verts_array[face[1]]
                        v2 = verts_array[face[2]]
                        
                        cross = np.cross(v1 - v0, v2 - v0)
                        area = np.linalg.norm(cross) / 2
                        
                        if area > 1e-12:  # Non-degenerate triangle
                            valid_faces.append(face[:3])  # Only use first 3 vertices
        
        print(f"Kept {len(valid_faces)} valid faces out of {len(faces)}")
        
        return verts_array.tolist(), valid_faces

class ImprovedSTLExporter:
    """Improved STL exporter with validation"""
    
    def __init__(self):
        self.validator = STLValidator()
    
    def export_ascii_stl(self, vertices: List[List[float]], faces: List[List[int]], filename: str) -> bool:
        """Export to ASCII STL format (more compatible)"""
        print(f"Exporting ASCII STL: {filename}")
        
        # Validate and fix geometry
        is_valid, issues = self.validator.validate_geometry(vertices, faces)
        if not is_valid:
            print("Geometry issues found:")
            for issue in issues[:10]:  # Show first 10 issues
                print(f"  - {issue}")
            print("Attempting to fix...")
            vertices, faces = self.validator.fix_geometry(vertices, faces)
        
        if not vertices or not faces:
            print("Error: No valid geometry to export")
            return False
        
        try:
            with open(filename, 'w') as f:
                f.write("solid destiny_character\n")
                
                triangle_count = 0
                for face in faces:
                    if len(face) >= 3:
                        try:
                            # Get vertices for this triangle
                            v0 = np.array(vertices[face[0]], dtype=np.float64)
                            v1 = np.array(vertices[face[1]], dtype=np.float64)
                            v2 = np.array(vertices[face[2]], dtype=np.float64)
                            
                            # Calculate normal
                            normal = np.cross(v1 - v0, v2 - v0)
                            normal_length = np.linalg.norm(normal)
                            
                            if normal_length > 1e-12:
                                normal = normal / normal_length
                            else:
                                normal = np.array([0.0, 0.0, 1.0])
                            
                            # Ensure no NaN values
                            normal = np.nan_to_num(normal)
                            v0 = np.nan_to_num(v0)
                            v1 = np.nan_to_num(v1)
                            v2 = np.nan_to_num(v2)
                            
                            # Write triangle
                            f.write(f"  facet normal {normal[0]:.6f} {normal[1]:.6f} {normal[2]:.6f}\n")
                            f.write("    outer loop\n")
                            f.write(f"      vertex {v0[0]:.6f} {v0[1]:.6f} {v0[2]:.6f}\n")
                            f.write(f"      vertex {v1[0]:.6f} {v1[1]:.6f} {v1[2]:.6f}\n")
                            f.write(f"      vertex {v2[0]:.6f} {v2[1]:.6f} {v2[2]:.6f}\n")
                            f.write("    endloop\n")
                            f.write("  endfacet\n")
                            
                            triangle_count += 1
                        
                        except (IndexError, ValueError) as e:
                            print(f"Skipping invalid triangle: {e}")
                            continue
                
                f.write("endsolid destiny_character\n")
                
                print(f"Exported {triangle_count} triangles to {filename}")
                return triangle_count > 0
        
        except IOError as e:
            print(f"Error writing STL file: {e}")
            return False
    
    def export_binary_stl(self, vertices: List[List[float]], faces: List[List[int]], filename: str) -> bool:
        """Export to binary STL format (more compact)"""
        print(f"Exporting binary STL: {filename}")
        
        # Validate and fix geometry first
        is_valid, issues = self.validator.validate_geometry(vertices, faces)
        if not is_valid:
            print("Geometry issues found, fixing...")
            vertices, faces = self.validator.fix_geometry(vertices, faces)
        
        if not vertices or not faces:
            print("Error: No valid geometry to export")
            return False
        
        try:
            with open(filename, 'wb') as f:
                # Write 80-byte header
                header = b'Destiny 2 Character Model - Generated by d2stl'
                header += b'\0' * (80 - len(header))
                f.write(header)
                
                # Count valid triangles first
                valid_triangles = []
                for face in faces:
                    if len(face) >= 3:
                        try:
                            v0 = np.array(vertices[face[0]], dtype=np.float32)
                            v1 = np.array(vertices[face[1]], dtype=np.float32)
                            v2 = np.array(vertices[face[2]], dtype=np.float32)
                            
                            # Check for valid triangle
                            if not (np.any(np.isnan(v0)) or np.any(np.isnan(v1)) or np.any(np.isnan(v2))):
                                normal = np.cross(v1 - v0, v2 - v0)
                                if np.linalg.norm(normal) > 1e-12:
                                    valid_triangles.append((v0, v1, v2, normal))
                        except (IndexError, ValueError):
                            continue
                
                # Write number of triangles
                f.write(struct.pack('<I', len(valid_triangles)))
                
                # Write triangles
                for v0, v1, v2, normal in valid_triangles:
                    # Normalize normal
                    normal_length = np.linalg.norm(normal)
                    if normal_length > 0:
                        normal = normal / normal_length
                    else:
                        normal = np.array([0.0, 0.0, 1.0], dtype=np.float32)
                    
                    # Write normal (3 floats)
                    f.write(struct.pack('<fff', float(normal[0]), float(normal[1]), float(normal[2])))
                    
                    # Write vertices (3 * 3 floats)
                    f.write(struct.pack('<fff', float(v0[0]), float(v0[1]), float(v0[2])))
                    f.write(struct.pack('<fff', float(v1[0]), float(v1[1]), float(v1[2])))
                    f.write(struct.pack('<fff', float(v2[0]), float(v2[1]), float(v2[2])))
                    
                    # Write attribute byte count (0)
                    f.write(struct.pack('<H', 0))
                
                print(f"Exported {len(valid_triangles)} triangles to {filename}")
                return len(valid_triangles) > 0
        
        except IOError as e:
            print(f"Error writing binary STL file: {e}")
            return False