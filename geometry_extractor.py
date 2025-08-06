#!/usr/bin/env python3
"""
Destiny 2 Geometry Extractor
Integrates with MontevenDynamicExtractor and processes actual game geometry
"""

import os
import json
import struct
import sqlite3
import subprocess
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from pathlib import Path

class DestinyManifestDB:
    """Handler for Destiny manifest SQLite database"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
    
    def get_item_definition(self, item_hash: int) -> Optional[Dict]:
        """Get item definition from manifest"""
        cursor = self.conn.cursor()
        # Destiny uses signed 32-bit hashes, convert if needed
        if item_hash > 2147483647:
            item_hash = item_hash - 4294967296
        
        cursor.execute("SELECT json FROM DestinyInventoryItemDefinition WHERE id = ?", (item_hash,))
        row = cursor.fetchone()
        
        if row:
            return json.loads(row['json'])
        return None
    
    def get_race_definition(self, race_hash: int) -> Optional[Dict]:
        """Get race definition from manifest"""
        cursor = self.conn.cursor()
        if race_hash > 2147483647:
            race_hash = race_hash - 4294967296
        
        cursor.execute("SELECT json FROM DestinyRaceDefinition WHERE id = ?", (race_hash,))
        row = cursor.fetchone()
        
        if row:
            return json.loads(row['json'])
        return None
    
    def get_class_definition(self, class_hash: int) -> Optional[Dict]:
        """Get class definition from manifest"""
        cursor = self.conn.cursor()
        if class_hash > 2147483647:
            class_hash = class_hash - 4294967296
        
        cursor.execute("SELECT json FROM DestinyClassDefinition WHERE id = ?", (class_hash,))
        row = cursor.fetchone()
        
        if row:
            return json.loads(row['json'])
        return None

class GeometryProcessor:
    """Process 3D geometry from Destiny 2 files"""
    
    def __init__(self, packages_path: str = None):
        self.packages_path = packages_path
        self.extracted_models = {}
        self.base_meshes = {}
    
    def extract_item_geometry(self, item_hash: int, output_dir: str) -> Optional[str]:
        """Extract geometry for a specific item using MontevenDynamicExtractor"""
        if not self.packages_path:
            print("Warning: No packages path provided, using placeholder geometry")
            return None
        
        # Check if MontevenDynamicExtractor is available
        mde_path = self.find_mde_executable()
        if not mde_path:
            print("MontevenDynamicExtractor not found, using placeholder geometry")
            return None
        
        output_file = os.path.join(output_dir, f"item_{item_hash}.fbx")
        
        # Run MontevenDynamicExtractor
        try:
            cmd = [
                mde_path,
                "-p", self.packages_path,
                "-o", output_dir,
                "-n", f"item_{item_hash}",
                "-i", str(item_hash),
                "-t"  # Extract textures
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and os.path.exists(output_file):
                return output_file
            else:
                print(f"MDE failed for item {item_hash}: {result.stderr}")
                return None
                
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            print(f"Error running MDE for item {item_hash}: {e}")
            return None
    
    def find_mde_executable(self) -> Optional[str]:
        """Find MontevenDynamicExtractor executable"""
        possible_paths = [
            "MontevenDynamicExtractor.exe",
            "./MontevenDynamicExtractor.exe",
            os.path.expanduser("~/MontevenDynamicExtractor.exe"),
            "/usr/local/bin/MontevenDynamicExtractor.exe"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        return None
    
    def load_fbx_geometry(self, fbx_path: str) -> Dict[str, Any]:
        """Load geometry from FBX file (requires FBX SDK or alternative)"""
        # For now, return placeholder geometry structure
        # In a full implementation, you'd use FBX SDK, Assimp, or Blender Python API
        return {
            "vertices": [],
            "faces": [],
            "normals": [],
            "uvs": [],
            "materials": []
        }
    
    def create_character_base(self, race_type: int, gender_type: int, class_type: int) -> Dict[str, Any]:
        """Create base character mesh based on race, gender, class"""
        # Character base meshes would be extracted from Destiny 2 packages
        # For now, return enhanced placeholder based on character type
        
        if class_type == 0:  # Titan
            scale = 1.1  # Bulkier
            torso_width = 0.9
        elif class_type == 1:  # Hunter
            scale = 1.0  # Normal
            torso_width = 0.7
        else:  # Warlock
            scale = 1.05  # Slightly taller
            torso_width = 0.8
        
        # Generate enhanced character mesh
        vertices = []
        faces = []
        
        # Head
        head_verts = self.create_head_geometry(race_type, gender_type, scale)
        vertices.extend(head_verts)
        
        # Torso
        torso_start = len(vertices)
        torso_verts = self.create_torso_geometry(torso_width, scale)
        vertices.extend(torso_verts)
        
        # Arms
        arms_start = len(vertices)
        arms_verts = self.create_arms_geometry(scale)
        vertices.extend(arms_verts)
        
        # Legs
        legs_start = len(vertices)
        legs_verts = self.create_legs_geometry(scale)
        vertices.extend(legs_verts)
        
        # Generate faces for all body parts
        faces.extend(self.create_head_faces(0))
        faces.extend(self.create_torso_faces(torso_start))
        faces.extend(self.create_arms_faces(arms_start))
        faces.extend(self.create_legs_faces(legs_start))
        
        return {
            "vertices": vertices,
            "faces": faces,
            "race_type": race_type,
            "gender_type": gender_type,
            "class_type": class_type
        }
    
    def create_head_geometry(self, race_type: int, gender_type: int, scale: float) -> List[List[float]]:
        """Create head geometry based on race and gender"""
        # Different races have different head shapes
        if race_type == 0:  # Human
            head_scale = 0.5 * scale
        elif race_type == 1:  # Awoken
            head_scale = 0.52 * scale  # Slightly elongated
        else:  # Exo
            head_scale = 0.48 * scale  # More angular
        
        # Basic head box
        return [
            [-head_scale, -head_scale, 1.5 * scale], [head_scale, -head_scale, 1.5 * scale],
            [head_scale, head_scale, 1.5 * scale], [-head_scale, head_scale, 1.5 * scale],
            [-head_scale, -head_scale, 1.0 * scale], [head_scale, -head_scale, 1.0 * scale],
            [head_scale, head_scale, 1.0 * scale], [-head_scale, head_scale, 1.0 * scale],
        ]
    
    def create_torso_geometry(self, width: float, scale: float) -> List[List[float]]:
        """Create torso geometry"""
        return [
            [-width * scale, -0.4 * scale, 1.0 * scale], [width * scale, -0.4 * scale, 1.0 * scale],
            [width * scale, 0.4 * scale, 1.0 * scale], [-width * scale, 0.4 * scale, 1.0 * scale],
            [-width * scale, -0.4 * scale, 0.0], [width * scale, -0.4 * scale, 0.0],
            [width * scale, 0.4 * scale, 0.0], [-width * scale, 0.4 * scale, 0.0],
        ]
    
    def create_arms_geometry(self, scale: float) -> List[List[float]]:
        """Create arms geometry"""
        arm_vertices = []
        
        # Left arm
        arm_vertices.extend([
            [-1.2 * scale, -0.2 * scale, 0.8 * scale], [-0.9 * scale, -0.2 * scale, 0.8 * scale],
            [-0.9 * scale, 0.2 * scale, 0.8 * scale], [-1.2 * scale, 0.2 * scale, 0.8 * scale],
            [-1.2 * scale, -0.2 * scale, -0.2 * scale], [-0.9 * scale, -0.2 * scale, -0.2 * scale],
            [-0.9 * scale, 0.2 * scale, -0.2 * scale], [-1.2 * scale, 0.2 * scale, -0.2 * scale],
        ])
        
        # Right arm
        arm_vertices.extend([
            [0.9 * scale, -0.2 * scale, 0.8 * scale], [1.2 * scale, -0.2 * scale, 0.8 * scale],
            [1.2 * scale, 0.2 * scale, 0.8 * scale], [0.9 * scale, 0.2 * scale, 0.8 * scale],
            [0.9 * scale, -0.2 * scale, -0.2 * scale], [1.2 * scale, -0.2 * scale, -0.2 * scale],
            [1.2 * scale, 0.2 * scale, -0.2 * scale], [0.9 * scale, 0.2 * scale, -0.2 * scale],
        ])
        
        return arm_vertices
    
    def create_legs_geometry(self, scale: float) -> List[List[float]]:
        """Create legs geometry"""
        return [
            # Left leg
            [-0.4 * scale, -0.2 * scale, 0.0], [-0.1 * scale, -0.2 * scale, 0.0],
            [-0.1 * scale, 0.2 * scale, 0.0], [-0.4 * scale, 0.2 * scale, 0.0],
            [-0.4 * scale, -0.2 * scale, -1.5 * scale], [-0.1 * scale, -0.2 * scale, -1.5 * scale],
            [-0.1 * scale, 0.2 * scale, -1.5 * scale], [-0.4 * scale, 0.2 * scale, -1.5 * scale],
            
            # Right leg
            [0.1 * scale, -0.2 * scale, 0.0], [0.4 * scale, -0.2 * scale, 0.0],
            [0.4 * scale, 0.2 * scale, 0.0], [0.1 * scale, 0.2 * scale, 0.0],
            [0.1 * scale, -0.2 * scale, -1.5 * scale], [0.4 * scale, -0.2 * scale, -1.5 * scale],
            [0.4 * scale, 0.2 * scale, -1.5 * scale], [0.1 * scale, 0.2 * scale, -1.5 * scale],
        ]
    
    def create_head_faces(self, offset: int) -> List[List[int]]:
        """Create face indices for head"""
        return [
            [offset+0, offset+1, offset+2], [offset+0, offset+2, offset+3],  # top
            [offset+4, offset+7, offset+6], [offset+4, offset+6, offset+5],  # bottom
            [offset+0, offset+4, offset+5], [offset+0, offset+5, offset+1],  # front
            [offset+2, offset+6, offset+7], [offset+2, offset+7, offset+3],  # back
            [offset+0, offset+3, offset+7], [offset+0, offset+7, offset+4],  # left
            [offset+1, offset+5, offset+6], [offset+1, offset+6, offset+2],  # right
        ]
    
    def create_torso_faces(self, offset: int) -> List[List[int]]:
        """Create face indices for torso"""
        return self.create_head_faces(offset)  # Same structure
    
    def create_arms_faces(self, offset: int) -> List[List[int]]:
        """Create face indices for arms"""
        faces = []
        # Left arm
        faces.extend(self.create_head_faces(offset))
        # Right arm
        faces.extend(self.create_head_faces(offset + 8))
        return faces
    
    def create_legs_faces(self, offset: int) -> List[List[int]]:
        """Create face indices for legs"""
        faces = []
        # Left leg
        faces.extend(self.create_head_faces(offset))
        # Right leg  
        faces.extend(self.create_head_faces(offset + 8))
        return faces
    
    def apply_equipment_geometry(self, base_mesh: Dict, equipment_items: List[Dict]) -> Dict[str, Any]:
        """Apply equipment geometry to base character mesh"""
        combined_vertices = list(base_mesh["vertices"])
        combined_faces = list(base_mesh["faces"])
        
        for item in equipment_items:
            item_hash = item.get("itemHash")
            item_geometry = self.get_equipment_geometry(item_hash)
            
            if item_geometry:
                # Merge equipment geometry with base mesh
                vertex_offset = len(combined_vertices)
                combined_vertices.extend(item_geometry["vertices"])
                
                # Adjust face indices for merged geometry
                for face in item_geometry["faces"]:
                    adjusted_face = [vertex_offset + idx for idx in face]
                    combined_faces.append(adjusted_face)
        
        return {
            "vertices": combined_vertices,
            "faces": combined_faces,
            "materials": base_mesh.get("materials", [])
        }
    
    def get_equipment_geometry(self, item_hash: int) -> Optional[Dict[str, Any]]:
        """Get geometry for a specific equipment item"""
        # Try to load from extracted FBX files or generate placeholder
        if item_hash in self.extracted_models:
            return self.extracted_models[item_hash]
        
        # Generate placeholder equipment geometry based on item type
        # This would be replaced with actual extracted geometry
        equipment_vertices, equipment_faces = self.generate_equipment_placeholder(item_hash)
        
        geometry = {
            "vertices": equipment_vertices,
            "faces": equipment_faces
        }
        
        self.extracted_models[item_hash] = geometry
        return geometry
    
    def generate_equipment_placeholder(self, item_hash: int) -> Tuple[List[List[float]], List[List[int]]]:
        """Generate placeholder geometry for equipment items"""
        # Create simple geometry based on hash (deterministic but varied)
        np.random.seed(item_hash % 1000000)
        
        # Generate a simple piece of equipment (helmet, chest, etc.)
        vertices = []
        faces = []
        
        # Create a simple box with slight variations
        size = 0.3 + (item_hash % 100) * 0.01
        height = 0.2 + (item_hash % 50) * 0.01
        
        vertices = [
            [-size, -size, 1.0], [size, -size, 1.0], [size, size, 1.0], [-size, size, 1.0],
            [-size, -size, 1.0 + height], [size, -size, 1.0 + height], [size, size, 1.0 + height], [-size, size, 1.0 + height],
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