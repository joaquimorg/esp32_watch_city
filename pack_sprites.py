import os
import re
import glob
import json
from PIL import Image

def convert_to_rgb565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

def export_image(name, img, f):
    w, h = img.size
    
    print(f'const int {name}_w = {w};', file=f)
    print(f'const int {name}_h = {h};', file=f)
    print(f'const uint16_t {name}[] PROGMEM = {{', file=f)
    pixels = img.convert('RGBA').getdata()
    arr = []
    for r, g, b, a in pixels:
        if a < 180:
            val = 0xF81F # Magenta for transparent
        else:
            val = convert_to_rgb565(r, g, b)
        val = ((val & 0xFF) << 8) | (val >> 8)
        arr.append(f'0x{val:04X}')
        
    for i in range(0, len(arr), 16):
        print(','.join(arr[i:i+16]) + ',', file=f)
    print('};', file=f)

def get_tiles_data():
    with open('data.js', 'r', encoding='utf-8') as f:
        js_data = f.read()
    
    # We strip 'const TILE_DEFS = ' and the rest
    start_idx = js_data.find('const TILE_DEFS = [')
    end_idx = js_data.find('];\nconst METADATA = {')
    if start_idx == -1 or end_idx == -1:
        start_idx = js_data.find('const TILE_DEFS = [')
        end_idx = js_data.find('];\nvar METADATA')
        if start_idx == -1 or end_idx == -1:
            start_idx = js_data.find('var TILE_DEFS = [')
            end_idx = js_data.find('];\nvar METADATA')
            
    if start_idx != -1 and end_idx != -1:
        json_str = js_data[start_idx:end_idx+1].replace('var TILE_DEFS = ', '').replace('const TILE_DEFS = ', '')
        return json.loads(json_str)

    print("Error parsing data.js with regex fallbacks. Doing it dynamically.")
    return []

def main():
    tiles_data = get_tiles_data()
    if not tiles_data:
        print("Failed to load TILE_DEFS.")
        return
        
    tile_dict = { t['id']: t['src'] for t in tiles_data }
    
    used_ids = set()
    map_names = []
    map_files = glob.glob('include/maps/*.h')
    
    for mf in map_files:
        with open(mf, 'r', encoding='utf-8') as f:
            content = f.read()
            grid_match = re.search(r'grid\[10\]\[10\].*?=\s*\{(.*?)\}\s*;', content, re.DOTALL)
            if grid_match:
                nums = re.findall(r'\d+', grid_match.group(1))
                for num in nums:
                    used_ids.add(int(num))
                
            mname_match = re.search(r'const CityMap (map_\w+)', content)
            if mname_match:
                map_names.append(mname_match.group(1))

    print(f"Used tile IDs across maps: {used_ids}")
    
    with open('include/sprites.h', 'w', encoding='utf-8') as f:
        print('#ifndef SPRITES_H', file=f)
        print('#define SPRITES_H', file=f)
        print('#include <Arduino.h>', file=f)
        
        for t_id in used_ids:
            if t_id in tile_dict:
                img_path = tile_dict[t_id]
                img_path = img_path.replace('\\', '/')
                if os.path.exists(img_path):
                    img = Image.open(img_path)
                    export_image(f"tile_{t_id}", img, f)
                else:
                    print(f"File not found: {img_path}")
            else:
                print(f"Warning: Tile ID {t_id} not found in data.js")
        
        print(f"Mapped {len(used_ids)} tiles successfully.")
        
        print('\nvoid getTileImage(uint16_t id, const uint16_t*& img, int& w, int& h) {', file=f)
        print('  switch(id) {', file=f)
        for t_id in used_ids:
            if t_id in tile_dict:
                print(f'    case {t_id}: img = tile_{t_id}; w = tile_{t_id}_w; h = tile_{t_id}_h; break;', file=f)
        print('    default: img = nullptr; w = 0; h = 0; break;', file=f)
        print('  }', file=f)
        print('}\n', file=f)
                
        # Export Cars 
        cars = {
            'car_0': 'isometric/Vehicles/PNG/Taxi/taxi_SE.png',
            'car_1': 'isometric/Vehicles/PNG/Taxi/taxi_SW.png',
            'car_2': 'isometric/Vehicles/PNG/Taxi/taxi_NW.png',
            'car_3': 'isometric/Vehicles/PNG/Taxi/taxi_NE.png'
        }
        for name, path in cars.items():
            if os.path.exists(path):
                img = Image.open(path)
                export_image(name, img, f)
            else:
                print(f"Car image not found: {path}")

        print('\nvoid getCarImage(int dir, const uint16_t*& img, int& w, int& h) {', file=f)
        print('  switch(dir) {', file=f)
        print('    case 0: img = car_0; w = car_0_w; h = car_0_h; break;', file=f)
        print('    case 1: img = car_1; w = car_1_w; h = car_1_h; break;', file=f)
        print('    case 2: img = car_2; w = car_2_w; h = car_2_h; break;', file=f)
        print('    case 3: img = car_3; w = car_3_w; h = car_3_h; break;', file=f)
        print('    default: img = nullptr; w = 0; h = 0; break;', file=f)
        print('  }', file=f)
        print('}\n', file=f)
        
        print('#endif', file=f)
        
    with open('include/map_registry.h', 'w') as f:
        print('#ifndef MAP_REGISTRY_H', file=f)
        print('#define MAP_REGISTRY_H', file=f)
        print('#include "map_types.h"\n', file=f)
        for mf in map_files:
            bname = os.path.basename(mf)
            print(f'#include "maps/{bname}"', file=f)
        print('\nconst CityMap* const all_maps[] = {', file=f)
        for nm in map_names:
            print(f'  &{nm},', file=f)
        print('};', file=f)
        print(f'const int num_all_maps = {len(map_names)};', file=f)
        print('#endif', file=f)
    print("Optimization Complete.")

if __name__ == '__main__':
    main()
