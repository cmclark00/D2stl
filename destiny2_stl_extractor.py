#!/usr/bin/env python3
"""
Destiny 2 Character STL Extractor
Extracts 3D character models from Destiny 2 via Bungie API and converts to STL format
"""

import os
import json
import requests
import numpy as np
from typing import Dict, List, Optional, Tuple
import argparse
import sys
from manifest_downloader import ManifestDownloader, ManifestProcessor
from geometry_extractor import GeometryProcessor
from advanced_stl_exporter import AdvancedSTLExporter

class BungieAPI:
    """Interface for Bungie.net API"""
    
    BASE_URL = "https://www.bungie.net/Platform"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            "X-API-Key": api_key,
            "Content-Type": "application/json"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def get_manifest(self) -> Dict:
        """Get the Destiny manifest containing static definitions"""
        url = f"{self.BASE_URL}/Destiny2/Manifest/"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()["Response"]
    
    def search_destiny_player(self, display_name: str, membership_type: int = -1) -> Dict:
        """Search for a Destiny player by display name"""
        url = f"{self.BASE_URL}/Destiny2/SearchDestinyPlayer/{membership_type}/{display_name}/"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()["Response"]
    
    def get_profile(self, membership_type: int, membership_id: str, components: List[int]) -> Dict:
        """Get a player's profile with specified components"""
        components_str = ",".join(map(str, components))
        url = f"{self.BASE_URL}/Destiny2/{membership_type}/Profile/{membership_id}/?components={components_str}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()["Response"]
    
    def get_character(self, membership_type: int, membership_id: str, character_id: str, components: List[int]) -> Dict:
        """Get character data with specified components"""
        components_str = ",".join(map(str, components))
        url = f"{self.BASE_URL}/Destiny2/{membership_type}/Profile/{membership_id}/Character/{character_id}/?components={components_str}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()["Response"]

class DestinyManifest:
    """Handler for Destiny manifest data"""
    
    def __init__(self, manifest_data: Dict):
        self.manifest_data = manifest_data
        self.definitions = {}
    
    def load_definition_table(self, table_name: str) -> Dict:
        """Load a specific definition table from the manifest"""
        if table_name in self.definitions:
            return self.definitions[table_name]
        
        # In a real implementation, you'd download and parse the SQLite database
        # For now, we'll use the API endpoints for individual definitions
        self.definitions[table_name] = {}
        return self.definitions[table_name]
    
    def get_item_definition(self, item_hash: int) -> Optional[Dict]:
        """Get definition for a specific item"""
        # This would typically query the local SQLite database
        # For demo purposes, return a placeholder
        return {
            "displayProperties": {"name": f"Item {item_hash}"},
            "itemType": 2,
            "itemSubType": 0
        }

class CharacterRenderer:
    """3D character rendering and STL export with real geometry"""
    
    def __init__(self, api_key: str, packages_path: str = None):
        self.vertices = []
        self.faces = []
        self.textures = {}
        
        # Initialize manifest and geometry processors
        self.manifest_downloader = ManifestDownloader(api_key)
        self.manifest_processor = None
        self.geometry_processor = GeometryProcessor(packages_path)
        
        # Download and load manifest
        print("Downloading Destiny 2 manifest...")
        manifest_path = self.manifest_downloader.get_latest_manifest_path()
        if manifest_path:
            self.manifest_processor = ManifestProcessor(manifest_path)
            print(f"Loaded manifest: {manifest_path}")
        else:
            print("Warning: Could not load manifest, using placeholder data")
    
    def process_character_data(self, character_data: Dict, equipment_data: Dict) -> None:
        """Process character and equipment data for 3D rendering"""
        print("Processing character data with real geometry...")
        
        # Extract character base model information
        character_info = character_data.get("character", {}).get("data", {})
        race_type = character_info.get("raceType", 0)
        gender_type = character_info.get("genderType", 0)
        class_type = character_info.get("classType", 0)
        
        # Get race and class names from manifest
        if self.manifest_processor:
            race_def = self.manifest_processor.get_race_definition(race_type)
            class_def = self.manifest_processor.get_class_definition(class_type)
            gender_def = self.manifest_processor.get_gender_definition(gender_type)
            
            race_name = race_def.get("displayProperties", {}).get("name", "Unknown") if race_def else "Unknown"
            class_name = class_def.get("displayProperties", {}).get("name", "Unknown") if class_def else "Unknown"
            gender_name = gender_def.get("displayProperties", {}).get("name", "Unknown") if gender_def else "Unknown"
            
            print(f"Character: {gender_name} {race_name} {class_name}")
        else:
            print(f"Character: Race={race_type}, Gender={gender_type}, Class={class_type}")
        
        # Process equipment for 3D rendering
        equipment = equipment_data.get("equipment", {}).get("data", {}).get("items", [])
        render_items = []
        
        print("Processing equipped items...")
        for item in equipment:
            item_hash = item.get("itemHash")
            if item_hash and self.manifest_processor:
                # Get detailed item information from manifest
                item_render_info = self.manifest_processor.get_item_render_info(item_hash)
                if item_render_info:
                    item_name = item_render_info.get("name", "Unknown")
                    item_type = item_render_info.get("itemType", 0)
                    print(f"  - {item_name} (Hash: {item_hash}, Type: {item_type})")
                    
                    # Add instance-specific data
                    item_render_info["instanceId"] = item.get("itemInstanceId")
                    render_items.append(item_render_info)
        
        print(f"Found {len(render_items)} equipped items")
        
        # Generate character mesh with real geometry
        self.generate_character_mesh(race_type, gender_type, class_type, render_items)
    
    def get_item_render_data(self, item_hash: int, instance_id: str) -> Optional[Dict]:
        """Get 3D render data for a specific item"""
        # Placeholder for actual 3D render data extraction
        return {
            "itemHash": item_hash,
            "instanceId": instance_id,
            "geometry": "placeholder_geometry_data",
            "textures": "placeholder_texture_data"
        }
    
    def generate_character_mesh(self, race: int, gender: int, class_type: int, equipment: List[Dict]) -> None:
        """Generate 3D mesh for character with equipment using real geometry"""
        print("Generating character mesh with real geometry...")
        
        # Create character base mesh using geometry processor
        base_mesh = self.geometry_processor.create_character_base(race, gender, class_type)
        print(f"Created base character mesh with {len(base_mesh['vertices'])} vertices")
        
        # Apply equipment geometry
        if equipment:
            print("Combining equipment geometry...")
            combined_mesh = self.geometry_processor.apply_equipment_geometry(base_mesh, equipment)
            
            self.vertices = combined_mesh["vertices"]
            self.faces = combined_mesh["faces"]
            print(f"Final mesh: {len(self.vertices)} vertices, {len(self.faces)} faces")
        else:
            self.vertices = base_mesh["vertices"]
            self.faces = base_mesh["faces"]
            print("Using base character mesh only (no equipment)")
    
    def create_basic_humanoid(self) -> None:
        """Create basic humanoid mesh structure"""
        # Simple box representing character (placeholder)
        # Real implementation would use actual Destiny character base meshes
        
        # Define vertices for a simple character representation
        self.vertices = [
            # Head (top box)
            [-0.5, -0.5, 1.5], [0.5, -0.5, 1.5], [0.5, 0.5, 1.5], [-0.5, 0.5, 1.5],  # top
            [-0.5, -0.5, 1.0], [0.5, -0.5, 1.0], [0.5, 0.5, 1.0], [-0.5, 0.5, 1.0],  # bottom
            
            # Torso
            [-0.8, -0.4, 1.0], [0.8, -0.4, 1.0], [0.8, 0.4, 1.0], [-0.8, 0.4, 1.0],  # top
            [-0.8, -0.4, 0.0], [0.8, -0.4, 0.0], [0.8, 0.4, 0.0], [-0.8, 0.4, 0.0],  # bottom
            
            # Legs (simplified)
            [-0.3, -0.2, 0.0], [0.3, -0.2, 0.0], [0.3, 0.2, 0.0], [-0.3, 0.2, 0.0],  # top
            [-0.3, -0.2, -1.5], [0.3, -0.2, -1.5], [0.3, 0.2, -1.5], [-0.3, 0.2, -1.5],  # bottom
        ]
        
        # Define faces (triangles)
        self.faces = [
            # Head faces
            [0, 1, 2], [0, 2, 3],  # top
            [4, 7, 6], [4, 6, 5],  # bottom
            [0, 4, 5], [0, 5, 1],  # front
            [2, 6, 7], [2, 7, 3],  # back
            [0, 3, 7], [0, 7, 4],  # left
            [1, 5, 6], [1, 6, 2],  # right
            
            # Torso faces
            [8, 9, 10], [8, 10, 11],  # top
            [12, 15, 14], [12, 14, 13],  # bottom
            [8, 12, 13], [8, 13, 9],  # front
            [10, 14, 15], [10, 15, 11],  # back
            [8, 11, 15], [8, 15, 12],  # left
            [9, 13, 14], [9, 14, 10],  # right
            
            # Legs faces
            [16, 17, 18], [16, 18, 19],  # top
            [20, 23, 22], [20, 22, 21],  # bottom
            [16, 20, 21], [16, 21, 17],  # front
            [18, 22, 23], [18, 23, 19],  # back
            [16, 19, 23], [16, 23, 20],  # left
            [17, 21, 22], [17, 22, 18],  # right
        ]
    
    def apply_equipment_geometry(self, equipment_item: Dict) -> None:
        """Apply equipment geometry modifications to character mesh"""
        print(f"Applying equipment: {equipment_item.get('itemHash', 'unknown')}")
        # Placeholder for equipment mesh integration
        # Real implementation would merge equipment geometry with character base
    
    def export_to_stl(self, filename: str, character_info: Dict = None, equipment_info: List[Dict] = None) -> None:
        """Export the character mesh to optimized STL format"""
        print(f"Exporting character to STL: {filename}")
        
        # Use advanced STL exporter with optimization
        exporter = AdvancedSTLExporter()
        exporter.export_character_stl(
            self.vertices, 
            self.faces, 
            filename,
            character_info,
            equipment_info
        )

def main():
    parser = argparse.ArgumentParser(description="Extract Destiny 2 character models to STL")
    parser.add_argument("--api-key", required=True, help="Bungie API key")
    parser.add_argument("--player", required=True, help="Player display name")
    parser.add_argument("--character", type=int, default=0, help="Character index (0-2)")
    parser.add_argument("--output", default="character.stl", help="Output STL filename")
    parser.add_argument("--platform", type=int, default=-1, help="Platform type (-1=all, 1=Xbox, 2=PSN, 3=Steam, 4=Epic, 5=Stadia)")
    parser.add_argument("--packages", help="Path to Destiny 2 packages directory for high-fidelity geometry")
    parser.add_argument("--no-manifest", action="store_true", help="Skip manifest download (faster but less detailed)")
    
    args = parser.parse_args()
    
    try:
        # Initialize API client
        api = BungieAPI(args.api_key)
        
        # Search for player
        print(f"Searching for player: {args.player}")
        players = api.search_destiny_player(args.player, args.platform)
        
        if not players:
            print("Player not found!")
            return 1
        
        player = players[0]
        membership_type = player["membershipType"]
        membership_id = player["membershipId"]
        
        print(f"Found player: {player['displayName']} ({membership_id})")
        
        # Get profile with characters
        print("Getting player profile...")
        profile_components = [100, 200, 205]  # Characters, Equipment, ItemRender
        profile = api.get_profile(membership_type, membership_id, profile_components)
        
        characters = profile.get("characters", {}).get("data", {})
        if not characters:
            print("No characters found!")
            return 1
        
        character_ids = list(characters.keys())
        if args.character >= len(character_ids):
            print(f"Character index {args.character} not found. Available: 0-{len(character_ids)-1}")
            return 1
        
        selected_character_id = character_ids[args.character]
        print(f"Selected character: {selected_character_id}")
        
        # Get detailed character data
        character_components = [200, 205, 300, 302]  # Equipment, ItemRender, Items, ItemInstances
        character_data = api.get_character(membership_type, membership_id, selected_character_id, character_components)
        
        # Initialize renderer and process data
        packages_path = args.packages if hasattr(args, 'packages') else None
        renderer = CharacterRenderer(args.api_key, packages_path)
        renderer.process_character_data(character_data, character_data)
        
        # Export to STL with character and equipment info
        character_info = {
            "membership_type": membership_type,
            "membership_id": membership_id,
            "character_id": selected_character_id,
            "display_name": player['displayName']
        }
        
        equipment_list = character_data.get("equipment", {}).get("data", {}).get("items", [])
        renderer.export_to_stl(args.output, character_info, equipment_list)
        
        print(f"Successfully extracted character model to: {args.output}")
        return 0
        
    except requests.RequestException as e:
        print(f"API Error: {e}")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())