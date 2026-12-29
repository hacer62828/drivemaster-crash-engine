#include <stddef.h>
#include "dme_abi.h"

_Static_assert(sizeof(dme_vec3) == 12, "dme_vec3 must be three float32 values");
_Static_assert(offsetof(dme_world_config, abi_version) == 4,
               "world config ABI version offset changed");
_Static_assert(offsetof(dme_vehicle_definition, nodes) >
               offsetof(dme_vehicle_definition, part_count),
               "vehicle definition pointer fields must follow scalar metadata");
_Static_assert(DME_ABI_VERSION == 1u, "unexpected ABI version");

int main(void) {
    return sizeof(dme_vehicle_definition) == 0 ? 1 : 0;
}
