#!/usr/bin/env python3
"""
Advanced STL Exporter for Destiny 2 Characters
Handles mesh optimization, texture baking, and high-quality STL export
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import struct
import os
import json
from stl_validator import ImprovedSTLExporter

class MeshOptimizer:
    """Optimize mesh geometry for 3D printing"""
    
    def __init__(self):
        self.merge_threshold = 0.001  # Distance threshold for merging vertices
        self.normal_threshold = 0.98  # Cosine threshold for smooth normals
    
    def optimize_mesh(self, vertices: List[List[float]], faces: List[List[int]]) -> Tuple[List[List[float]], List[List[int]]]:
        """Optimize mesh by removing duplicates, fixing normals, etc."""
        print("Optimizing mesh...")
        
        # Convert to numpy arrays for processing
        verts_array = np.array(vertices, dtype=np.float32)
        faces_array = np.array(faces, dtype=np.int32)
        
        print(f"Input: {len(verts_array)} vertices, {len(faces_array)} faces")
        
        # Remove duplicate vertices
        unique_verts, unique_indices = self.remove_duplicate_vertices(verts_array)
        
        # Update face indices
        optimized_faces = self.update_face_indices(faces_array, unique_indices)
        
        # Remove degenerate faces
        valid_faces = self.remove_degenerate_faces(optimized_faces, unique_verts)
        
        # Ensure manifold mesh
        manifold_verts, manifold_faces = self.ensure_manifold(unique_verts, valid_faces)
        
        print(f"Optimized: {len(manifold_verts)} vertices, {len(manifold_faces)} faces")
        
        return manifold_verts.tolist(), manifold_faces.tolist()
    
    def remove_duplicate_vertices(self, vertices: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Remove duplicate vertices within merge threshold"""
        if len(vertices) == 0:
            return vertices, np.array([], dtype=np.int32)
        
        # Use a simple approach - for large meshes, consider using KDTree
        unique_vertices = [vertices[0]]
        vertex_map = [0]
        
        for i in range(1, len(vertices)):
            vertex = vertices[i]
            
            # Check if this vertex is close to any existing unique vertex
            found_duplicate = False
            for j, unique_vertex in enumerate(unique_vertices):
                if np.linalg.norm(vertex - unique_vertex) < self.merge_threshold:
                    vertex_map.append(j)
                    found_duplicate = True
                    break
            
            if not found_duplicate:
                vertex_map.append(len(unique_vertices))
                unique_vertices.append(vertex)
        
        return np.array(unique_vertices), np.array(vertex_map, dtype=np.int32)
    
    def update_face_indices(self, faces: np.ndarray, vertex_map: np.ndarray) -> np.ndarray:
        """Update face indices after vertex deduplication"""
        if len(faces) == 0:
            return faces
        
        updated_faces = faces.copy()
        for i in range(len(faces)):
            for j in range(len(faces[i])):
                if faces[i][j] < len(vertex_map):
                    updated_faces[i][j] = vertex_map[faces[i][j]]
        
        return updated_faces
    
    def remove_degenerate_faces(self, faces: np.ndarray, vertices: np.ndarray) -> np.ndarray:
        """Remove faces with duplicate vertices or zero area"""
        if len(faces) == 0:
            return faces
        
        valid_faces = []
        
        for face in faces:
            if len(face) >= 3:
                # Check for duplicate vertex indices
                if len(set(face)) == len(face):
                    # Check for zero area (collinear vertices)
                    if len(face) >= 3 and all(idx < len(vertices) for idx in face[:3]):
                        v0, v1, v2 = vertices[face[0]], vertices[face[1]], vertices[face[2]]
                        cross_product = np.cross(v1 - v0, v2 - v0)
                        area = np.linalg.norm(cross_product) / 2
                        
                        if area > 1e-6:  # Non-zero area threshold
                            valid_faces.append(face)
        
        return np.array(valid_faces) if valid_faces else np.array([]).reshape(0, 3)
    
    def ensure_manifold(self, vertices: np.ndarray, faces: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Ensure mesh is manifold (printable)"""
        # For now, return as-is. Full manifold repair is complex
        # In a production system, you'd implement edge-manifold checks
        return vertices, faces

class TextureProcessor:
    """Process textures and materials for character appearance"""
    
    def __init__(self):
        self.shader_cache = {}
    
    def process_item_shaders(self, item_data: Dict, manifest_processor) -> Dict[str, Any]:
        """Process shader and dye information for an item"""
        shader_info = {
            "base_color": [0.8, 0.8, 0.8],  # Default gray
            "metallic": 0.0,
            "roughness": 0.5,
            "emission": [0.0, 0.0, 0.0]
        }
        
        # Extract shader information from item data
        if "defaultDamageType" in item_data:
            damage_type = item_data["defaultDamageType"]
            shader_info["base_color"] = self.get_damage_type_color(damage_type)
        
        # Process any available dye information
        if "quality" in item_data:
            quality = item_data["quality"]
            shader_info["metallic"] = min(quality.get("infusionCategoryHashes", [0])[0] / 1000000.0, 1.0)
        
        return shader_info
    
    def get_damage_type_color(self, damage_type: int) -> List[float]:
        """Get color based on damage type"""
        damage_colors = {
            1: [1.0, 0.0, 0.0],  # Kinetic - Red
            2: [0.0, 1.0, 1.0],  # Arc - Cyan
            3: [1.0, 0.5, 0.0],  # Solar - Orange
            4: [0.5, 0.0, 1.0],  # Void - Purple
            6: [0.0, 1.0, 0.0],  # Stasis - Green
            7: [1.0, 1.0, 0.0],  # Strand - Yellow
        }
        return damage_colors.get(damage_type, [0.8, 0.8, 0.8])
    
    def bake_vertex_colors(self, vertices: List[List[float]], shader_info: Dict) -> List[List[float]]:
        """Bake shader colors into vertex colors for visualization"""
        base_color = shader_info.get("base_color", [0.8, 0.8, 0.8])
        
        # For now, apply uniform color to all vertices
        # In a full implementation, you'd sample textures and apply lighting
        vertex_colors = []
        for vertex in vertices:
            # You could modify color based on vertex position, normals, etc.
            vertex_colors.append(base_color)
        
        return vertex_colors

class AdvancedSTLExporter:
    """Advanced STL exporter with optimization and quality features"""
    
    def __init__(self):
        self.optimizer = MeshOptimizer()
        self.texture_processor = TextureProcessor()
        self.improved_exporter = ImprovedSTLExporter()
    
    def export_character_stl(self, vertices: List[List[float]], faces: List[List[int]], 
                           filename: str, character_info: Dict = None, 
                           equipment_info: List[Dict] = None) -> None:
        """Export character mesh to STL with optimization"""
        print(f"Exporting optimized character STL: {filename}")
        
        if not vertices or not faces:
            print("Warning: Empty mesh, creating placeholder")
            vertices, faces = self.create_placeholder_mesh()
        
        # Optimize mesh
        opt_vertices, opt_faces = self.optimizer.optimize_mesh(vertices, faces)
        
        if not opt_vertices or not opt_faces:
            print("Warning: Optimization resulted in empty mesh, using original")
            opt_vertices, opt_faces = vertices, faces
        
        # Try binary STL first, fallback to ASCII if it fails
        success = self.improved_exporter.export_binary_stl(opt_vertices, opt_faces, filename)
        
        if not success:
            print("Binary STL export failed, trying ASCII format...")
            ascii_filename = filename.replace('.stl', '_ascii.stl')
            success = self.improved_exporter.export_ascii_stl(opt_vertices, opt_faces, ascii_filename)
            if success:
                print(f"ASCII STL exported successfully: {ascii_filename}")
            else:
                print("Both binary and ASCII STL export failed!")
        
        # Create metadata file
        self.write_metadata(filename, character_info, equipment_info)
        
        print(f"STL export complete: {filename}")
    
    def create_placeholder_mesh(self) -> Tuple[List[List[float]], List[List[int]]]:
        """Create a simple placeholder mesh if no geometry is available"""
        # Simple character silhouette
        vertices = [
            [-0.5, -0.5, 0.0], [0.5, -0.5, 0.0], [0.5, 0.5, 0.0], [-0.5, 0.5, 0.0],  # base
            [-0.3, -0.3, 2.0], [0.3, -0.3, 2.0], [0.3, 0.3, 2.0], [-0.3, 0.3, 2.0],  # top
        ]
        
        faces = [
            [0, 1, 2], [0, 2, 3],  # bottom
            [4, 7, 6], [4, 6, 5],  # top
            [0, 4, 5], [0, 5, 1],  # front
            [2, 6, 7], [2, 7, 3],  # back
            [0, 3, 7], [0, 7, 4],  # left
            [1, 5, 6], [1, 6, 2],  # right
        ]
        
        return vertices, faces
    
    def write_binary_stl(self, vertices: List[List[float]], faces: List[List[int]], filename: str) -> None:
        """Write mesh to binary STL format"""
        with open(filename, 'wb') as f:
            # Write 80-byte header
            header = b'Destiny 2 Character Model - Generated by d2stl' + b'\0' * (80 - 44)
            f.write(header)
            
            # Write number of triangles
            num_triangles = len(faces)
            f.write(struct.pack('<I', num_triangles))
            
            # Write triangles
            for face in faces:
                if len(face) >= 3:
                    # Get vertices for this triangle
                    v0 = np.array(vertices[face[0]])
                    v1 = np.array(vertices[face[1]])
                    v2 = np.array(vertices[face[2]])
                    
                    # Calculate normal
                    normal = np.cross(v1 - v0, v2 - v0)
                    normal_length = np.linalg.norm(normal)
                    if normal_length > 0:
                        normal = normal / normal_length
                    else:
                        normal = np.array([0.0, 0.0, 1.0])
                    
                    # Write normal (3 floats)
                    f.write(struct.pack('<fff', float(normal[0]), float(normal[1]), float(normal[2])))
                    
                    # Write vertices (3 * 3 floats)
                    f.write(struct.pack('<fff', float(v0[0]), float(v0[1]), float(v0[2])))
                    f.write(struct.pack('<fff', float(v1[0]), float(v1[1]), float(v1[2])))
                    f.write(struct.pack('<fff', float(v2[0]), float(v2[1]), float(v2[2])))
                    
                    # Write attribute byte count (usually 0)
                    f.write(struct.pack('<H', 0))
    
    def write_metadata(self, stl_filename: str, character_info: Dict = None, equipment_info: List[Dict] = None) -> None:
        """Write metadata file with character and equipment information"""
        metadata_filename = stl_filename.replace('.stl', '_metadata.json')
        
        metadata = {
            "stl_file": os.path.basename(stl_filename),
            "generated_by": "Destiny 2 STL Character Extractor",
            "character": character_info or {},
            "equipment": equipment_info or [],
            "notes": "This 3D model was extracted from Destiny 2 character data for personal use only."
        }
        
        with open(metadata_filename, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Metadata saved: {metadata_filename}")