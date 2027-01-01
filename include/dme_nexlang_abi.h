#ifndef DRIVEMASTER_NEXLANG_ABI_H
#define DRIVEMASTER_NEXLANG_ABI_H

#include <stdint.h>

#if defined(_WIN32)
#define DME_NEXLANG_API __declspec(dllimport)
#else
#define DME_NEXLANG_API
#endif

#ifdef __cplusplus
extern "C" {
#endif

/* Borrowed span ABI. The host owns the data and must keep it alive during the
 * call. This layout matches compiler/nexlang_frontend/include/nexlang_native_abi.h.
 */
typedef struct nexlang_buffer {
    void *data;
    uint64_t byte_length;
} nexlang_buffer;

/* Exported by src/nexlang/dme_engine.nexl. */
DME_NEXLANG_API int64_t dme_kernel_abi_version(void);
DME_NEXLANG_API int64_t dme_kernel_version(void);
DME_NEXLANG_API int64_t dme_beam_solve_f32(
    nexlang_buffer *input, nexlang_buffer *output);
DME_NEXLANG_API int64_t dme_auto_rig_f32(
    nexlang_buffer *vertices, int64_t vertex_count,
    nexlang_buffer *nodes, nexlang_buffer *beams,
    nexlang_buffer *vertex_map, nexlang_buffer *summary);
DME_NEXLANG_API int64_t dme_solve_beam_batch(
    nexlang_buffer *nodes, int64_t node_count,
    nexlang_buffer *beams, int64_t beam_count,
    double delta_seconds, int64_t iteration_count);
DME_NEXLANG_API int64_t dme_solve_anti_roll_f32(
    nexlang_buffer *nodes, nexlang_buffer *velocities, int64_t node_count,
    nexlang_buffer *beams, int64_t beam_count, double delta_seconds);
DME_NEXLANG_API int64_t dme_attach_parts_f32(
    nexlang_buffer *nodes, int64_t base_node_count,
    nexlang_buffer *beams, int64_t base_beam_count,
    nexlang_buffer *part_centers, nexlang_buffer *part_profiles,
    int64_t part_count, nexlang_buffer *summary);
DME_NEXLANG_API int64_t dme_apply_contact(
    nexlang_buffer *nodes, nexlang_buffer *velocities,
    int64_t node_count, nexlang_buffer *contacts,
    int64_t contact_byte_offset);
DME_NEXLANG_API int64_t dme_step_world_f32(
    nexlang_buffer *nodes, nexlang_buffer *velocities, int64_t node_count,
    nexlang_buffer *beams, int64_t beam_count,
    nexlang_buffer *contacts, int64_t contact_count,
    double delta_seconds, int64_t iterations,
    double gravity_x, double gravity_y, double gravity_z);
DME_NEXLANG_API int64_t dme_reconcile_velocity_f32(
    nexlang_buffer *previous_nodes, nexlang_buffer *nodes,
    nexlang_buffer *velocities, int64_t node_count,
    double delta_seconds, double damping);

#ifdef __cplusplus
}
#endif

#endif
