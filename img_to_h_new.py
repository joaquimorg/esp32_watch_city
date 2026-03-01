import sys
from PIL import Image

def convert_to_rgb565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

def convert_image(image_path, output_path):
    img = Image.open(image_path).convert('RGB')
    
    # We generated it as 240x320, just make sure
    img = img.resize((240, 320), Image.Resampling.NEAREST)
    pixels = img.getdata()
    
    with open(output_path, 'w') as f:
        print('#ifndef BACKGROUND_H', file=f)
        print('#define BACKGROUND_H', file=f)
        print('#include <Arduino.h>', file=f)
        print('const uint16_t background_image[76800] PROGMEM = {', file=f)
        
        arr = []
        for r, g, b in pixels:
            val = convert_to_rgb565(r, g, b)
            val = ((val & 0xFF) << 8) | (val >> 8)
            arr.append('0x{:04X}'.format(val))
            
        for i in range(0, len(arr), 16):
            print(','.join(arr[i:i+16]) + ',', file=f)
            
        print('};', file=f)
        print('#endif', file=f)
        
    print(f"Successfully converted {image_path} to {output_path}")

if __name__ == "__main__":
    convert_image('city_bg.png', 'include/background.h')
