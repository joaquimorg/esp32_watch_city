import os
import glob
import json

city_files = sorted(glob.glob('isometric/City/PNG/*.png'))
bldg_files = sorted(glob.glob('isometric/Buildings/PNG/*.png'))
all_files = city_files + bldg_files

try:
    with open('isometric/City/tiles_metadata.json', 'r') as f:
        full_meta = json.load(f)
except Exception:
    full_meta = {}

tile_definitions = []
js_metadata = {}
default_meta = {"nw":"pavement", "ne":"pavement", "sw":"pavement", "se":"pavement"}

for i, filepath in enumerate(all_files):
    filepath = filepath.replace('\\', '/')
    filename = os.path.basename(filepath)
    
    tile_definitions.append({
        'id': i,
        'name': f"{'City' if 'City' in filepath else 'Bldg'} {filename.split('_')[-1].split('.')[0]}",
        'key': filename.split('.')[0],
        'src': filepath
    })
    
    if 'cityTiles' in filename:
        js_metadata[i] = full_meta.get(filename, default_meta)
    else:
        js_metadata[i] = default_meta

with open('data.js', 'w', encoding='utf-8') as f:
    f.write(f"const TILE_DEFS = {json.dumps(tile_definitions, indent=2)};\n")
    f.write(f"const METADATA = {json.dumps(js_metadata, indent=2)};\n")
