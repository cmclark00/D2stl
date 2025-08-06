# Destiny 2 STL Character Extractor - Claude Development Notes

## Project Overview
A Python tool that extracts 3D character models from Destiny 2 using the Bungie API and converts them to STL format for 3D printing. The tool creates models based on your actual in-game character with their equipped armor and weapons.

## Architecture

### Core Components

**Main Extractor (`destiny2_stl_extractor.py`)**
- Primary entry point with command-line interface
- Handles Bungie API authentication and character data retrieval
- Orchestrates the entire extraction pipeline

**Bungie API Interface**
- Searches for players across all platforms
- Retrieves character profiles with equipment data
- Gets detailed item information and render components

**Manifest System (`manifest_downloader.py`)**
- Downloads and caches Bungie's item definition database
- Parses SQLite manifest for accurate item names and properties
- Handles race/gender/class definitions for character customization

**Geometry Processing (`geometry_extractor.py`)**
- Creates character base meshes with race/gender/class proportions
- Applies equipment-specific geometry modifications
- Integrates with MontevenDynamicExtractor for high-fidelity models
- Handles mesh combination and optimization

**STL Export System (`advanced_stl_exporter.py`, `stl_validator.py`)**
- Advanced mesh optimization (removes duplicates, fixes normals)
- Binary and ASCII STL format support with validation
- Automatic geometry fixing for corrupted meshes
- Metadata generation with character and equipment details

## Key Features

### Character Accuracy
- **Race-specific proportions**: Human/Awoken/Exo have different head shapes
- **Gender variations**: Different scaling and body features
- **Class-specific builds**: Titans are bulkier, Hunters lean, Warlocks taller
- **Equipment integration**: Each armor piece adds unique geometry

### API Integration
- **Real character data**: Pulls actual equipped items from Bungie servers
- **Cross-platform support**: Works with Xbox, PlayStation, Steam, Epic Games
- **Equipment identification**: Shows exact names and types of all equipped items
- **Manifest parsing**: Uses Bungie's item database for accurate information

### 3D Printing Optimization
- **Mesh validation**: Checks for and fixes geometry issues
- **Duplicate removal**: Optimizes vertex count for smaller files
- **Manifold assurance**: Ensures printable, watertight geometry
- **Format flexibility**: Binary STL (compact) or ASCII STL (compatible)

## Current Implementation Status

### ✅ Fully Working
- Bungie API integration and authentication
- Character and equipment data retrieval
- Manifest download and parsing
- Enhanced character base mesh generation
- Equipment-specific geometry variations
- STL optimization and validation
- Cross-platform player search
- Metadata generation

### ⚠️ Placeholder Implementation
- **Character geometry**: Uses enhanced boxes instead of actual Destiny models
- **Equipment meshes**: Generates variations but not game-accurate geometry
- **Textures**: Basic shader/color processing

### 🔧 Advanced Features (Requires Additional Setup)
- **High-fidelity models**: Requires MontevenDynamicExtractor + game files
- **Real Destiny geometry**: Needs integration with community extraction tools
- **Texture mapping**: Full shader and material processing

## Usage Examples

### Basic Character Extraction
```bash
python destiny2_stl_extractor.py \
  --api-key YOUR_API_KEY \
  --player "PlayerName" \
  --output character.stl
```

### Multi-Character Extraction
```bash
# Extract all three characters
python destiny2_stl_extractor.py --api-key KEY --player "Name" --character 0 --output titan.stl
python destiny2_stl_extractor.py --api-key KEY --player "Name" --character 1 --output hunter.stl  
python destiny2_stl_extractor.py --api-key KEY --player "Name" --character 2 --output warlock.stl
```

### High-Fidelity Mode
```bash
python destiny2_stl_extractor.py \
  --api-key YOUR_API_KEY \
  --player "PlayerName" \
  --packages "/path/to/destiny2/packages" \
  --output hd_character.stl
```

## API Requirements

### Bungie API Key
- Register at https://www.bungie.net/en/Application
- Create new application and copy API key
- Required for all API calls

### Player Name Encoding
- Special characters need URL encoding: `#` becomes `%23`, space becomes `%20`
- Example: `"Player Name#1234"` → `"Player%20Name%231234"`

### Rate Limits
- 25 requests per second per application
- Manifest caching reduces API calls
- Character data is cached between runs

## File Structure

```
d2stl/
├── destiny2_stl_extractor.py     # Main application
├── manifest_downloader.py        # Bungie manifest handling
├── geometry_extractor.py         # 3D mesh processing
├── advanced_stl_exporter.py      # STL optimization/export
├── stl_validator.py              # Geometry validation/fixing
├── requirements.txt              # Python dependencies
├── README.md                     # User documentation
├── setup_guide.md               # Advanced setup instructions
├── CLAUDE.md                    # This development file
└── manifest_cache/              # Downloaded manifest files
    └── manifest_*.db
```

## Output Files

### STL Models
- **character.stl**: Optimized binary STL (compact, fast loading)
- **character_ascii.stl**: ASCII STL (universal compatibility)

### Metadata
- **character_metadata.json**: Complete character and equipment details
- Includes player info, character IDs, equipped item data
- Useful for debugging and documentation

## Dependencies

### Required Python Packages
```
requests>=2.31.0    # HTTP requests for Bungie API
numpy>=1.24.0       # Numerical computing for 3D math
```

### Optional Components
- **MontevenDynamicExtractor**: For high-fidelity geometry extraction
- **Destiny 2 game files**: Packages directory for real model data

## Troubleshooting

### Common Issues

**"Player not found"**
- Check exact spelling and capitalization
- Try URL encoding special characters
- Use different platform values (-1 for all platforms)

**"STL file is corrupted"**
- Tool now includes automatic geometry validation and fixing
- Both binary and ASCII export options available
- Validation removes invalid triangles and fixes normals

**"Could not load manifest"**
- Check internet connection and API key validity
- Tool can run with cached data if manifest download fails
- Manifest files are cached locally to reduce API calls

**"MontevenDynamicExtractor not found"**
- Tool falls back to enhanced placeholder geometry
- Download MDE from GitHub releases for high-fidelity models
- Ensure it's in PATH or current directory

## Development Notes

### Geometry Generation Philosophy
The tool creates **enhanced placeholder geometry** that reflects character characteristics:
- Different races have different head proportions
- Classes have different body builds and scaling
- Equipment adds unique geometry variations based on item hashes
- All geometry is deterministic based on character/equipment data

### STL Quality Assurance
- Automatic geometry validation checks for common issues
- Duplicate vertex removal and face optimization
- Normal vector calculation and validation
- Manifold mesh assurance for 3D printing compatibility

### Future Enhancement Opportunities
- Integration with community model repositories
- Advanced texture baking and color mapping
- Support for custom poses and animations
- Batch processing for multiple characters/players

## Legal Considerations
This tool is for personal, non-commercial use only. Destiny 2 character models and assets are owned by Bungie, Inc. Users must comply with Bungie's Terms of Service and applicable copyright laws.

The tool extracts character appearance data via official APIs for personal projects, cosplay reference, and 3D printing applications only.