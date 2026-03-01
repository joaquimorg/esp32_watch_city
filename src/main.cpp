#include <Arduino.h>
#include <TFT_eSPI.h>
#include "sprites.h"
#include "map_registry.h"

namespace {

TFT_eSPI tft;
TFT_eSprite spr = TFT_eSprite(&tft);

constexpr int GRID_W = 10;
constexpr int GRID_H = 10;
const uint16_t* currentMapGrid = nullptr;
const CityMap* currentMapInfo = nullptr;

constexpr int TILE_W_HALF = 66;
constexpr int TILE_H_HALF = 33;
float currentOffsetX = 120.0f;
float currentOffsetY = 30.0f;
float targetOffsetX = 120.0f;
float targetOffsetY = 30.0f;

constexpr uint16_t TRANSPARENT_COLOR = 0x1FF8;

struct Car {
  float tx, ty;
  float speed;
  int direction;
  float start_tx, start_ty;
  int start_dir;
};

// Max supported cars in a scene
constexpr int MAX_CARS = 10;
Car cars[MAX_CARS];
int numCars = 0;

unsigned long lastFrameMs = 0;
unsigned long lastMapGenMs = 0;
constexpr unsigned long kFrameIntervalMs = 50; // 20 FPS
constexpr unsigned long kMapIntervalMs = 60000;

void loadMap(int mapIndex) {
  if (mapIndex < 0 || mapIndex >= num_all_maps) return;
  const CityMap* m = all_maps[mapIndex];
  currentMapGrid = m->grid;
  currentMapInfo = m;
  
  numCars = 0;
  for (int i = 0; i < m->num_paths && numCars < MAX_CARS; i++) {
    CarPath p;
    memcpy_P(&p, &m->paths[i], sizeof(CarPath));
    if (p.type == 1) { // Start node
      cars[numCars].tx = p.tx;
      cars[numCars].ty = p.ty;
      cars[numCars].direction = p.direction;
      cars[numCars].start_tx = p.tx;
      cars[numCars].start_ty = p.ty;
      cars[numCars].start_dir = p.direction;
      cars[numCars].speed = 0.02f + static_cast<float>(random(0, 20)) / 1000.0f;
      numCars++;
    }
  }
  
  // Fallback if no start nodes were found in the exported project
  if (numCars == 0) {
    for (int i = 0; i < m->num_paths && numCars < MAX_CARS; i++) {
      CarPath p;
      memcpy_P(&p, &m->paths[i], sizeof(CarPath));
      cars[numCars].tx = p.tx;
      cars[numCars].ty = p.ty;
      cars[numCars].direction = p.direction;
      cars[numCars].start_tx = p.tx;
      cars[numCars].start_ty = p.ty;
      cars[numCars].start_dir = p.direction;
      cars[numCars].speed = 0.02f + static_cast<float>(random(0, 20)) / 1000.0f;
      numCars++;
    }
  }
}

void getTileScreenPos(int tx, int ty, int img_w, int img_h, int &x, int &y) {
  int screen_x = static_cast<int>(currentOffsetX) + (tx - ty) * TILE_W_HALF;
  int screen_y = static_cast<int>(currentOffsetY) + (tx + ty) * TILE_H_HALF;
  x = screen_x - img_w / 2;
  y = screen_y + 98 - img_h;
}


void drawTransparentImageToSprite(int x, int y, int w, int h, const uint16_t* img) {
  uint16_t* ptr = (uint16_t*)spr.getPointer();
  if (!ptr) {
    for (int cy = 0; cy < h; ++cy) {
      for (int cx = 0; cx < w; ++cx) {
        // Read from PROGMEM
        uint16_t color = pgm_read_word(&img[cy * w + cx]);
        if (color != TRANSPARENT_COLOR) {
          spr.drawPixel(x + cx, y + cy, color);
        }
      }
    }
    return;
  }
  
  for (int cy = 0; cy < h; ++cy) {
    int draw_y = y + cy;
    if (draw_y < 0 || draw_y >= 320) continue;
    for (int cx = 0; cx < w; ++cx) {
      int draw_x = x + cx;
      if (draw_x < 0 || draw_x >= 240) continue;
      
      uint16_t color = pgm_read_word(&img[cy * w + cx]);
      if (color != TRANSPARENT_COLOR) {
        ptr[draw_y * 240 + draw_x] = color;
      }
    }
  }
}

void drawTile(int tx, int ty) {
  if (!currentMapGrid) return;
  uint16_t tileId = pgm_read_word(currentMapGrid + (tx * GRID_H + ty));
  if (tileId == 0) return; // skip transparent/null tiles

  const uint16_t* img = nullptr;
  int w = 0, h = 0;
  
  getTileImage(tileId, img, w, h);
  
  if (!img) return;

  int draw_x, draw_y;
  getTileScreenPos(tx, ty, w, h, draw_x, draw_y);
  drawTransparentImageToSprite(draw_x, draw_y, w, h, img);
}

void drawCar(const Car &car) {
  const uint16_t* img = nullptr;
  int w = 0, h = 0;
  
  getCarImage(car.direction, img, w, h);
  
  if (!img) return;

  int screen_x = static_cast<int>(currentOffsetX) + (car.tx - car.ty) * TILE_W_HALF;
  int screen_y = static_cast<int>(currentOffsetY) + (car.tx + car.ty) * TILE_H_HALF;
  
  int draw_x = screen_x - w / 2;
  int draw_y = screen_y + 46 - h;
  
  drawTransparentImageToSprite(draw_x, draw_y, w, h, img);
}

void updateAndRender() {
  unsigned long now = millis();
  int viewIndex = (now / 15000) % 4;
  switch(viewIndex) {
    case 0: targetOffsetX = 120; targetOffsetY = 30; break;
    case 1: targetOffsetX = -210; targetOffsetY = -140; break;
    case 2: targetOffsetX = 120; targetOffsetY = -300; break;
    case 3: targetOffsetX = 450; targetOffsetY = -140; break;
  }
  
  // Smoothly interpolate current towards target
  currentOffsetX += (targetOffsetX - currentOffsetX) * 0.02f;
  currentOffsetY += (targetOffsetY - currentOffsetY) * 0.02f;
  
  for (int i = 0; i < numCars; i++) {
    Car &car = cars[i];
    float old_tx = car.tx;
    float old_ty = car.ty;
    
    if (car.direction == 0) car.tx += car.speed;
    else if (car.direction == 1) car.ty += car.speed;
    else if (car.direction == 2) car.tx -= car.speed;
    else if (car.direction == 3) car.ty -= car.speed;
    
    int cx = static_cast<int>(round(car.tx));
    int cy = static_cast<int>(round(car.ty));
    
    bool passed = false;
    if (car.direction == 0 && old_tx < cx && car.tx >= cx) passed = true;
    if (car.direction == 1 && old_ty < cy && car.ty >= cy) passed = true;
    if (car.direction == 2 && old_tx > cx && car.tx <= cx) passed = true;
    if (car.direction == 3 && old_ty > cy && car.ty <= cy) passed = true;
    
    if (passed && currentMapInfo) {
      car.tx = static_cast<float>(cx);
      car.ty = static_cast<float>(cy);
      for (int j = 0; j < currentMapInfo->num_paths; j++) {
        CarPath p;
        memcpy_P(&p, &currentMapInfo->paths[j], sizeof(CarPath));
        if (static_cast<int>(round(p.tx)) == cx && static_cast<int>(round(p.ty)) == cy) {
           if (p.type == 2) { // End node: teleports back to origin!
              car.tx = car.start_tx;
              car.ty = car.start_ty;
              car.direction = car.start_dir;
           } else {
              car.direction = p.direction; // Follow path natively
           }
           break;
        }
      }
    }
    
    if (car.tx > 9.9f || car.tx < 0.0f || car.ty > 9.9f || car.ty < 0.0f) {
       if (car.tx > 9.9f) car.tx = 9.9f;
       if (car.tx < 0.0f) car.tx = 0.0f;
       if (car.ty > 9.9f) car.ty = 9.9f;
       if (car.ty < 0.0f) car.ty = 0.0f;
       car.tx = car.start_tx;
       car.ty = car.start_ty;
       car.direction = car.start_dir;
    }
  }

  uint16_t baseColor = tft.color565(53, 234, 100);
  baseColor = (baseColor >> 8) | (baseColor << 8);
  spr.fillSprite(baseColor); 
  
  for (int sum = -2; sum <= GRID_W + GRID_H + 2; sum++) {
    for (int tx = 0; tx < GRID_W; tx++) {
      int ty = sum - tx;
      if (ty >= 0 && ty < GRID_H) {
        drawTile(tx, ty);
      }
    }
  }
  
  for (int i = 0; i < numCars; i++) {
     drawCar(cars[i]);
  }

  spr.pushSprite(0, 0);
}

} // End anonymous namespace

void setup() {
  Serial.begin(115200);
  randomSeed(micros());

  // Not needed: if (!LittleFS.begin(true)) ...

  tft.init();
  tft.setRotation(2);
  
  spr.setColorDepth(16);
  void* ptr = spr.createSprite(240, 320);
  if (!ptr) {
    Serial.println("Not enough RAM for 16-bit buffer. Falling back to 8-bit.");
    spr.setColorDepth(8);
    spr.createSprite(240, 320);
  }
  
  loadMap(random(0, num_all_maps));
}

void loop() {
  unsigned long now = millis();
  
  if (now - lastMapGenMs >= kMapIntervalMs) {
    lastMapGenMs = now;
    loadMap(random(0, num_all_maps));
  }

  if (now - lastFrameMs >= kFrameIntervalMs) {
    lastFrameMs = now;
    updateAndRender();
  }
}
