# Watch City ESP32

An isometric city viewer featuring moving vehicles, pathfinding, and dynamic camera panning, running on an ESP32 micro-controller and a TFT LCD.

## Screenshots

- **The HTML5 Map Editor:** ![Editor Screenshot](assets/editor.png)
- **ESP32 Display Output:** ![ESP32 Screenshot](assets/esp32.jpg)

## Features
- **Isometric Graphics**: Pseudo-3D city rendering using isometric map tiles.
- **Traffic Simulation**: Cars drive around the city following roads and intersections autonomously.
- **Dynamic Camera**: Smooth automatic camera panning around the city view.
- **Custom HTML Editor**: Comes with a sophisticated, user-friendly HTML5 editor to paint your own city block by block and define traffic paths.
- **High-Speed Rendering**: Optimized C++ drawing using direct memory access and PROGMEM arrays to squeeze 3MB of graphical assets and high framerates out of the ESP32.

## Hardware & Wiring

This project was built and configured for an **ESP32-S2** (specifically the WEMOS Lolin S2 Mini profile) and a **ST7789 SPI TFT display**. 

### LCD Connections

| TFT Pin | ESP32-S2 Pin  | Description |
| ------- | ------------- | ----------- |
| MISO    | 40            | SPI MISO    |
| MOSI    | 36            | SPI MOSI    |
| SCLK    | 37            | SPI Clock   |
| CS      | 34            | Chip Select |
| DC      | 35            | Data/Command|
| RST     | 38            | Reset       |

*Note: Depending on your exact display module, some might not expose the MISO pin.*

## How to Build and Upload

This project uses **PlatformIO** for dependency management, compilation, and flashing. We have also bundled a custom Python pipeline that handles asset compression and compilation in one go.

### Prerequisites

1. Install **Python 3**.
2. Install **PlatformIO Core** (CLI) or the VSCode PlatformIO extension.
3. Install the required python libraries by running:
   ```bash
   pip install pyserial Pillow
   ```

### Build Steps

1. Plug in your ESP32-S2 to your computer via USB.
2. Run the automated build script from the command line at the project root:
   ```bash
   python build_and_upload.py
   ```
3. The script will first compress all the `.png` image tiles required by your maps and parse them into highly-optimized C header files inside the `include` folder.
4. It will then automatically prompt you to select the correct COM port.
5. Type the respective comport number, and the firmware will be automatically compiled and flashed!

## The Map Editor (`editor_pro.html`)

You don't need to code to design new levels! You can create your own city maps from scratch using the included HTML5 Editor.
1. Simply double-click on `editor_pro.html` to open it in any modern web browser. No local server required.
2. Select isometric tiles (roads, buildings, parks) from the categorized library and paint them onto the 10x10 canvas grid.
3. Draw traffic directional routes for the vehicles using the path tools.
4. When finished designing, **export your map** to generate a C++ header file (`map_[name].h`), and save/move it into your `include/maps/` directory. 
5. That's it! The `pack_sprites.py` script will automatically detect the new map on your next compilation, optimize only the graphics it requires, and embed your new island into the ESP32 firmware dynamically.

## Credits & Assets

All the beautiful, high-quality isometric graphic assets used in this project are kindly provided by [Kenney](https://www.kenney.nl) and [opengameart.org](https://opengameart.org/content/isometric-vehicles-1). We highly recommend checking out their amazing library of public domain game assets!
