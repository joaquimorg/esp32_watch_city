import os
import random
from PIL import Image
import json

def load_tiles():
    with open('classify_tiles.py', 'r') as f:
        # We know we printed the output in the previous run.
        pass
        
    folder = 'isometricCity/PNG'
    # Use the classification rules we found
    buildings = []
    roads = []
    grass = []
    
    for filename in sorted(os.listdir(folder)):
        if not filename.endswith('.png'): continue
        filepath = os.path.join(folder, filename)
        img = Image.open(filepath).convert('RGBA')
        pixels = img.getdata()
        grass_pixels = 0
        road_pixels = 0
        solid_pixels = 0
        for r, g, b, a in pixels:
            if a > 100:
                solid_pixels += 1
                if g > r and g > b and g > 100:
                    grass_pixels += 1
                elif abs(r-g) < 20 and abs(g-b) < 20 and 50 < r < 150:
                    road_pixels += 1
                    
        w, h = img.size
        if solid_pixels == 0: solid_pixels = 1
        g_pct = grass_pixels / solid_pixels
        r_pct = road_pixels / solid_pixels
        
        if h > 110:
            buildings.append(img)
        elif r_pct > 0.3:
            roads.append(img)
        elif g_pct > 0.1:
            grass.append(img)
            
    # fallback if empty
    if not grass and buildings: grass = buildings
    if not roads and buildings: roads = buildings
    
    return buildings, roads, grass

def generate_map():
    buildings, roads, grass = load_tiles()
    
    # 5x5 isometric grid
    grid_w = 6
    grid_h = 6
    
    # map logic: x=2 is road, y=2 is road
    # otherwise building or grass
    
    # Resulting image size 240x320
    out_img = Image.new('RGBA', (240, 320), (53, 234, 100, 255)) # grass base
    
    tile_w_half = 66
    tile_h_half = 33
    offset_x = 120 # center horizontally
    offset_y = -30 # start a bit high
    
    # We must draw back-to-front (painter's algorithm)
    # in isometric, sort by x + y
    cells = []
    for x in range(grid_w):
        for y in range(grid_h):
            cells.append((x, y))
            
    cells.sort(key=lambda c: c[0] + c[1])
    
    # to store paths for the C++ code
    path_1 = None # x=2 road
    path_2 = None # y=2 road
    
    for x, y in cells:
        screen_x = offset_x + (x - y) * tile_w_half
        screen_y = offset_y + (x + y) * tile_h_half
        
        # choose tile
        if x == 2 or y == 2:
            tile = random.choice(roads)
        else:
            if random.random() > 0.3:
                tile = random.choice(buildings)
            else:
                tile = random.choice(grass)
                
        # tile is drawn from bottom-center or top-left?
        # Typically isometric tiles have their center at a specific spot.
        # usually bottom-center of the tile base aligns with screen_x, screen_y
        # but let's just assume top-left is screen_x - tile.width/2, screen_y - tile.height + 66
        draw_x = int(screen_x - tile.width / 2)
        draw_y = int(screen_y - tile.height + 66) # 66 is base height
        
        # Paste with alpha
        out_img.paste(tile, (draw_x, draw_y), tile)
        
    out_img = out_img.convert('RGB')
    out_img.save('city_bg.png')
    
    # Calculate path screen coordinates
    # Path 1: x=2, y goes from 0 to grid_h-1
    # Path 2: y=2, x goes from 0 to grid_w-1
    def get_screen(x, y):
        return (offset_x + (x - y) * tile_w_half, offset_y + (x + y) * tile_h_half + 33)
        
    p1_start = get_screen(2, 0)
    p1_end = get_screen(2, grid_h - 1)
    
    p2_start = get_screen(0, 2)
    p2_end = get_screen(grid_w - 1, 2)
    
    with open('paths.json', 'w') as f:
        json.dump({
            "p1": [p1_start, p1_end],
            "p2": [p2_start, p2_end]
        }, f)
        
    print("Generated city_bg.png and paths.json")

if __name__ == "__main__":
    generate_map()
