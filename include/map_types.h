#ifndef MAP_TYPES_H
#define MAP_TYPES_H

#include <Arduino.h>

struct CarPath {
  float tx, ty;
  int direction; // 0=SE, 1=SW, 2=NW, 3=NE
  int type; // 0=Normal, 1=Start, 2=End
};

struct CityMap {
  const uint16_t* grid; // Pointer to 10x10 array
  const CarPath* paths;
  int num_paths;
};

#endif
