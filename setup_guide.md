# Advanced Setup Guide - Real Character Geometry

For the most accurate character models that look exactly like your in-game character, you'll need additional components:

## Option 1: Full Fidelity Setup (Recommended)

### Prerequisites
1. **Bungie API Key** - Get from https://www.bungie.net/en/Application
2. **MontevenDynamicExtractor** - Download from https://github.com/MontagueM/MontevenDynamicExtractor/releases
3. **Destiny 2 Game Files** (if available)

### Setup Steps

1. **Install Python Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Download MontevenDynamicExtractor**
   ```bash
   # Download the latest release for your platform
   # Place MontevenDynamicExtractor.exe in your PATH or current directory
   ```

3. **Locate Destiny 2 Packages** (if you have the game installed elsewhere)
   ```bash
   # Steam: ~/.steam/steam/steamapps/common/Destiny 2/packages/
   # Epic: ~/EpicGames/Destiny2/packages/
   # Battle.net: ~/Games/Destiny 2/packages/
   ```

4. **Run with Full Geometry**
   ```bash
   python destiny2_stl_extractor.py \
     --api-key YOUR_API_KEY \
     --player "YourGamertag" \
     --packages "/path/to/destiny2/packages" \
     --output my_character_hd.stl
   ```

## Option 2: API-Only Setup (Simplified)

If you don't have access to game files, the tool will still work with detailed character information and enhanced geometry:

```bash
python destiny2_stl_extractor.py \
  --api-key YOUR_API_KEY \
  --player "YourGamertag" \
  --output my_character.stl
```

This creates enhanced character models with:
- ✅ Accurate race/gender/class proportions
- ✅ Equipment-specific geometry variations
- ✅ Proper character scaling
- ✅ Optimized STL output
- ⚠️ Simplified geometry (not game-accurate meshes)

## Option 3: Community Resources

### Destiny STL Generator
- Visit: https://www.destinystlgenerator.com/
- Provides pre-extracted models without needing items in-game
- Outputs STL files ready for 3D printing

### Discord Community
- Join Destiny model extraction Discord communities
- Request specific models from community members
- Access shared Google Drive with extracted models

## Understanding the Output

The tool generates:
- **character.stl** - Optimized 3D model
- **character_metadata.json** - Character and equipment details
- **Console output** - Extraction progress and item details

### Character Information Extracted
- Race (Human/Awoken/Exo) with appropriate proportions
- Gender-specific scaling and features  
- Class type (Titan/Hunter/Warlock) body shapes
- All equipped armor pieces with proper identification
- Shader and color information

### Equipment Details
For each equipped item, you'll see:
```
Processing equipped items...
  - Helm of Saint-14 (Hash: 2994074226, Type: 2)
  - Devastation Complex (Hash: 4089568772, Type: 2) 
  - Synthoceps (Hash: 3286820654, Type: 2)
  ...
```

## Troubleshooting

### "MontevenDynamicExtractor not found"
- Download from GitHub releases
- Ensure it's in your PATH or current directory
- The tool falls back to enhanced placeholder geometry

### "Could not load manifest"
- Check your internet connection
- Verify API key is valid
- The tool can still run with cached character data

### "Player not found"
- Verify exact spelling of gamertag
- Try different platform values (-1 for all platforms)
- Some names may have special characters

## Legal Notice

This tool extracts character data for personal, non-commercial use only. Respect Bungie's Terms of Service and copyright laws. The extracted models are for personal projects, cosplay, and 3D printing only.