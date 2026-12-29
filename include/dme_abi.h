#ifndef DRIVEMASTER_CRASH_ENGINE_ABI_H
#define DRIVEMASTER_CRASH_ENGINE_ABI_H

/*
 * DriveMaster Crash Engine public C ABI contract.
 * This header defines data exchange only; it contains no physics implementation.
 * Nexlang owns the simulation and must eventually emit these C-callable exports.
 */

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define DME_ABI_VERSION 1u

typedef int32_t dme_status;
enum {
    DME_STATUS_OK = 0,
    DME_STATUS_INVALID_ARGUMENT = 1,
    DME_STATUS_ABI_MISMATCH = 2,
    DME_STATUS_CAPACITY_TOO_SMALL = 3,
    DME_STATUS_NOT_FOUND = 4,
    DME_STATUS_INTERNAL_ERROR = 5
};

typedef uint32_t dme_node_flags;
enum {
    DME_NODE_FIXED = 1u << 0,
    DME_NODE_DISABLED = 1u << 1
};

typedef uint32_t dme_part_flags;
enum {
    DME_PART_ATTACHED = 1u << 0,
    DME_PART_DETACHED = 1u << 1,
    DME_PART_DISABLED = 1u << 2
};

typedef uint32_t dme_event_type;
enum {
    DME_EVENT_BEAM_YIELDED = 1,
    DME_EVENT_BEAM_BROKEN = 2,
    DME_EVENT_PART_DETACHED = 3,
    DME_EVENT_CONTACT_IGNORED = 4
};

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
    uint32_t max_contacts_per_step;
    dme_vec3 gravity_world;
} dme_world_config;

/* Vehicle definitions are borrowed only for the duration of dme_create_vehicle. */
typedef struct dme_node_definition {
    dme_vec3 rest_position_local;
    float inverse_mass;
    uint32_t flags;
} dme_node_definition;

typedef struct dme_beam_definition {
    uint32_t node_a;
    uint32_t node_b;
    float rest_length;
    float stiffness;
    float damping;
    float yield_strain;
    float break_strain;
    float damage_rate;
} dme_beam_definition;

typedef struct dme_part_definition {
    uint32_t part_id;
    uint32_t anchor_node;
    float detach_damage;
    uint32_t flags;
} dme_part_definition;

typedef struct dme_vehicle_definition {
    uint32_t struct_size;
    uint32_t abi_version;
    uint32_t node_count;
    uint32_t beam_count;
    uint32_t part_count;
    float contact_radius;
    const dme_node_definition *nodes;
    const dme_beam_definition *beams;
    const dme_part_definition *parts;
} dme_vehicle_definition;

/* Contact frame: point, normal and relative velocity are vehicle-local.
 * relative_velocity_local = vehicle contact velocity minus other-body contact velocity.
 * normal_local points in the direction of the impulse applied to this vehicle.
 * impulse_estimate is a non-negative impulse magnitude in N*s.
 */
typedef struct dme_contact {
    uint32_t struct_size;
    uint32_t abi_version;
    uint64_t contact_id;
    uint64_t vehicle_id;
    uint64_t other_body_id;
    dme_vec3 point_local;
    dme_vec3 normal_local;
    dme_vec3 relative_velocity_local;
    float impulse_estimate;
    float simulation_time;
} dme_contact;

typedef struct dme_node_state {
    dme_vec3 position_local;
    dme_vec3 velocity_local;
    uint32_t flags;
    float damage;
} dme_node_state;

typedef struct dme_part_state {
    uint32_t part_id;
    uint32_t flags;
    dme_vec3 position_local;
    dme_vec3 velocity_local;
    float damage;
} dme_part_state;

typedef struct dme_part_event {
    uint32_t struct_size;
    uint32_t event_type;
    uint64_t event_id;
    uint64_t vehicle_id;
    uint32_t subject_id;
    uint32_t reserved;
    dme_vec3 position_local;
    dme_vec3 velocity_local;
    float simulation_time;
} dme_part_event;

typedef struct dme_world_stats {
    uint32_t struct_size;
    uint32_t abi_version;
    uint64_t completed_steps;
    uint64_t submitted_contacts;
    uint64_t rejected_contacts;
    uint32_t active_vehicles;
    uint32_t queued_events;
} dme_world_stats;

/* Opaque world handle. Its internal representation belongs to Nexlang. */
typedef struct dme_world dme_world;

uint32_t dme_abi_version(void);
dme_status dme_create_world(const dme_world_config *config, dme_world **output_world);
void dme_destroy_world(dme_world *world);

dme_status dme_create_vehicle(dme_world *world, uint64_t vehicle_id,
                              const dme_vehicle_definition *definition);
dme_status dme_destroy_vehicle(dme_world *world, uint64_t vehicle_id);
dme_status dme_submit_contact(dme_world *world, const dme_contact *contact);
dme_status dme_step(dme_world *world, float fixed_delta_seconds);

dme_status dme_read_nodes(dme_world *world, uint64_t vehicle_id,
                          dme_node_state *output, uint32_t capacity,
                          uint32_t *written);
dme_status dme_read_parts(dme_world *world, uint64_t vehicle_id,
                          dme_part_state *output, uint32_t capacity,
                          uint32_t *written);
dme_status dme_read_events(dme_world *world, dme_part_event *output,
                           uint32_t capacity, uint32_t *written);
dme_status dme_get_world_stats(dme_world *world, dme_world_stats *output);
dme_status dme_copy_last_error(dme_world *world, char *buffer,
                               uint32_t capacity, uint32_t *written);

#ifdef __cplusplus
}
#endif

#endif
