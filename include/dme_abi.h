#ifndef DRIVEMASTER_CRASH_ENGINE_ABI_H
#define DRIVEMASTER_CRASH_ENGINE_ABI_H

/*
 * DriveMaster Crash Engine public C ABI contract.
 * This header describes the boundary only. It is not a physics implementation.
 * The Nexlang compiler must eventually emit these exports with the target ABI.
 */

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define DME_ABI_VERSION 1u

typedef struct dme_vec3 {
    float x;
    float y;
    float z;
} dme_vec3;

typedef struct dme_world_config {
    uint32_t struct_size;
    uint32_t abi_version;
    float fixed_delta_seconds;
    uint32_t solver_iterations;
    uint32_t max_substeps;
} dme_world_config;

typedef struct dme_contact {
    uint32_t struct_size;
    uint32_t abi_version;
    uint64_t contact_id;
    uint64_t vehicle_id;
    uint64_t other_body_id;
    dme_vec3 point_world;
    dme_vec3 normal_world;
    dme_vec3 relative_velocity;
    float impulse_estimate;
    float simulation_time;
} dme_contact;

typedef struct dme_node_state {
    dme_vec3 position_local;
    dme_vec3 velocity_local;
    uint32_t flags;
    float damage;
} dme_node_state;

typedef struct dme_part_event {
    uint32_t event_type;
    uint32_t part_id;
    dme_vec3 position_world;
    dme_vec3 velocity_world;
} dme_part_event;

/* Opaque world handle. Its internal representation belongs to Nexlang. */
typedef struct dme_world dme_world;

uint32_t dme_abi_version(void);
dme_world *dme_create_world(const dme_world_config *config);
void dme_destroy_world(dme_world *world);
int32_t dme_create_vehicle(dme_world *world, uint64_t vehicle_id,
                           const void *vehicle_definition, uint32_t definition_size);
int32_t dme_submit_contact(dme_world *world, const dme_contact *contact);
int32_t dme_step(dme_world *world, float fixed_delta_seconds);
int32_t dme_read_nodes(dme_world *world, uint64_t vehicle_id,
                       dme_node_state *output, uint32_t capacity,
                       uint32_t *written);
int32_t dme_read_events(dme_world *world, dme_part_event *output,
                        uint32_t capacity, uint32_t *written);

#ifdef __cplusplus
}
#endif

#endif
