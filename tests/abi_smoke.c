#include <stddef.h>
#include "dme_abi.h"

_Static_assert(sizeof(dme_vec3) == 12, "dme_vec3 must be three float32 values");
_Static_assert(offsetof(dme_world_config, abi_version) == 4,
               "world config ABI version offset changed");

int main(void) {
    dme_world_config config = {0};
    dme_vehicle_definition vehicle = {0};
    dme_contact contact = {0};
    dme_node_state node = {0};
    dme_part_state part = {0};
    dme_part_event event = {0};
    dme_world_stats stats = {0};

    config.struct_size = (uint32_t)sizeof(config);
    config.abi_version = DME_ABI_VERSION;
    vehicle.struct_size = (uint32_t)sizeof(vehicle);
    vehicle.abi_version = DME_ABI_VERSION;
    contact.struct_size = (uint32_t)sizeof(contact);
    contact.abi_version = DME_ABI_VERSION;
    node.flags = DME_NODE_FIXED;
    part.flags = DME_PART_ATTACHED;
    event.event_type = DME_EVENT_PART_DETACHED;
    stats.struct_size = (uint32_t)sizeof(stats);
    (void)config;
    (void)vehicle;
    (void)contact;
    (void)node;
    (void)part;
    (void)event;
    (void)stats;
    return 0;
}
