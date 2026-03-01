#ifndef MAP_REGISTRY_H
#define MAP_REGISTRY_H
#include "map_types.h"

#include "maps/mapa2.h"
#include "maps/map_default.h"

const CityMap* const all_maps[] = {
  &map_mapa2,
  &map_default,
};
const int num_all_maps = 2;
#endif
