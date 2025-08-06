#!/usr/bin/env python3
"""
Destiny 2 Manifest Downloader
Downloads and processes the Destiny 2 manifest database containing item definitions
"""

import os
import json
import sqlite3
import zipfile
import requests
from typing import Dict, Optional, List
from pathlib import Path

class ManifestDownloader:
    """Download and manage Destiny 2 manifest database"""
    
    def __init__(self, api_key: str, cache_dir: str = "manifest_cache"):
        self.api_key = api_key
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.base_url = "https://www.bungie.net"
        self.headers = {"X-API-Key": api_key}
    
    def get_manifest_info(self) -> Dict:
        """Get current manifest information"""
        url = f"{self.base_url}/Platform/Destiny2/Manifest/"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()["Response"]
    
    def download_manifest_db(self, language: str = "en") -> Optional[str]:
        """Download the manifest database for specified language"""
        manifest_info = self.get_manifest_info()
        
        # Get the database URL for the specified language
        mobile_world_content = manifest_info.get("mobileWorldContentPaths", {})
        if language not in mobile_world_content:
            print(f"Language '{language}' not available. Available: {list(mobile_world_content.keys())}")
            language = "en"  # Fallback to English
        
        db_path_relative = mobile_world_content[language]
        db_url = f"{self.base_url}{db_path_relative}"
        
        # Check if we already have this version cached
        version = manifest_info.get("version", "unknown")
        cached_db_path = self.cache_dir / f"manifest_{language}_{version}.db"
        
        if cached_db_path.exists():
            print(f"Using cached manifest: {cached_db_path}")
            return str(cached_db_path)
        
        print(f"Downloading manifest database from: {db_url}")
        
        # Download the compressed database
        zip_path = self.cache_dir / f"manifest_{language}_{version}.zip"
        
        response = requests.get(db_url, headers=self.headers, stream=True)
        response.raise_for_status()
        
        with open(zip_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"Downloaded manifest zip: {zip_path}")
        
        # Extract the database
        with zipfile.ZipFile(zip_path, 'r') as zip_file:
            # The zip might contain .db or .content files
            db_files = [f for f in zip_file.namelist() if f.endswith('.db') or f.endswith('.content')]
            if not db_files:
                print(f"Warning: No .db or .content file found in manifest zip. Files: {zip_file.namelist()}")
                # Try to use any file as the database
                if zip_file.namelist():
                    db_file = zip_file.namelist()[0]
                    print(f"Using file: {db_file}")
                else:
                    raise Exception("No files found in manifest zip")
            else:
                db_file = db_files[0]
            
            zip_file.extract(db_file, self.cache_dir)
            
            # Rename to our cached filename
            extracted_path = self.cache_dir / db_file
            extracted_path.rename(cached_db_path)
        
        # Clean up zip file
        zip_path.unlink()
        
        print(f"Extracted manifest database: {cached_db_path}")
        return str(cached_db_path)
    
    def get_latest_manifest_path(self, language: str = "en") -> Optional[str]:
        """Get path to the latest manifest database"""
        return self.download_manifest_db(language)

class ManifestProcessor:
    """Process manifest data for character rendering"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
    
    def get_item_definition(self, item_hash: int) -> Optional[Dict]:
        """Get item definition with 3D rendering data"""
        cursor = self.conn.cursor()
        
        # Convert unsigned hash to signed if needed
        if item_hash > 2147483647:
            item_hash = item_hash - 4294967296
        
        cursor.execute("SELECT json FROM DestinyInventoryItemDefinition WHERE id = ?", (item_hash,))
        row = cursor.fetchone()
        
        if row:
            return json.loads(row['json'])
        return None
    
    def get_item_render_info(self, item_hash: int) -> Optional[Dict]:
        """Extract 3D render-specific information from item definition"""
        item_def = self.get_item_definition(item_hash)
        if not item_def:
            return None
        
        render_info = {
            "itemHash": item_hash,
            "name": item_def.get("displayProperties", {}).get("name", "Unknown"),
            "itemType": item_def.get("itemType", 0),
            "itemSubType": item_def.get("itemSubType", 0),
            "classType": item_def.get("classType", 3),  # 3 = any class
            "equipmentSlot": item_def.get("inventory", {}).get("bucketTypeHash", 0)
        }
        
        # Extract 3D content information
        if "gearset" in item_def:
            render_info["gearset"] = item_def["gearset"]
        
        # Look for 3D model references
        if "quality" in item_def:
            render_info["quality"] = item_def["quality"]
        
        # Extract any available geometry references
        if "geometry" in item_def:
            render_info["geometry"] = item_def["geometry"]
        
        # Check for shader/material info
        if "defaultDamageType" in item_def:
            render_info["damageType"] = item_def["defaultDamageType"]
        
        return render_info
    
    def get_equipment_slot_info(self, bucket_hash: int) -> Optional[Dict]:
        """Get information about equipment slot"""
        cursor = self.conn.cursor()
        
        if bucket_hash > 2147483647:
            bucket_hash = bucket_hash - 4294967296
        
        cursor.execute("SELECT json FROM DestinyInventoryBucketDefinition WHERE id = ?", (bucket_hash,))
        row = cursor.fetchone()
        
        if row:
            return json.loads(row['json'])
        return None
    
    def get_race_definition(self, race_hash: int) -> Optional[Dict]:
        """Get race definition for character customization"""
        cursor = self.conn.cursor()
        
        if race_hash > 2147483647:
            race_hash = race_hash - 4294967296
        
        cursor.execute("SELECT json FROM DestinyRaceDefinition WHERE id = ?", (race_hash,))
        row = cursor.fetchone()
        
        if row:
            return json.loads(row['json'])
        return None
    
    def get_class_definition(self, class_hash: int) -> Optional[Dict]:
        """Get class definition for character customization"""
        cursor = self.conn.cursor()
        
        if class_hash > 2147483647:
            class_hash = class_hash - 4294967296
        
        cursor.execute("SELECT json FROM DestinyClassDefinition WHERE id = ?", (class_hash,))
        row = cursor.fetchone()
        
        if row:
            return json.loads(row['json'])
        return None
    
    def get_gender_definition(self, gender_hash: int) -> Optional[Dict]:
        """Get gender definition for character customization"""
        cursor = self.conn.cursor()
        
        if gender_hash > 2147483647:
            gender_hash = gender_hash - 4294967296
        
        cursor.execute("SELECT json FROM DestinyGenderDefinition WHERE id = ?", (gender_hash,))
        row = cursor.fetchone()
        
        if row:
            return json.loads(row['json'])
        return None
    
    def list_available_tables(self) -> List[str]:
        """List all available definition tables"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        return tables
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()