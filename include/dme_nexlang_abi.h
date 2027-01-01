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
typedef struct dme_nexlang_buffer {
    void *data;
    uint64_t byte_length;
} dme_nexlang_buffer;

/* Exported by src/nexlang/dme_engine.nexl. */
DME_NEXLANG_API int64_t dme_kernel_abi_version(void);
DME_NEXLANG_API int64_t dme_kernel_version(void);
DME_NEXLANG_API int64_t dme_beam_solve_f32(
    dme_nexlang_buffer *input, dme_nexlang_buffer *output);
DME_NEXLANG_API int64_t dme_auto_rig_f32(
    dme_nexlang_buffer *vertices, int64_t vertex_count,
    dme_nexlang_buffer *nodes, dme_nexlang_buffer *beams,
    dme_nexlang_buffer *vertex_map, dme_nexlang_buffer *summary);
DME_NEXLANG_API int64_t dme_solve_beam_batch(
    dme_nexlang_buffer *nodes, int64_t node_count,
    dme_nexlang_buffer *beams, int64_t beam_count,
    double delta_seconds, int64_t iteration_count);
DME_NEXLANG_API int64_t dme_apply_contact(
    dme_nexlang_buffer *nodes, dme_nexlang_buffer *velocities,
    int64_t node_count, dme_nexlang_buffer *contacts,
    int64_t contact_byte_offset);
DME_NEXLANG_API int64_t dme_step_world_f32(
    dme_nexlang_buffer *nodes, dme_nexlang_buffer *velocities, int64_t node_count,
    dme_nexlang_buffer *beams, int64_t beam_count,
    dme_nexlang_buffer *contacts, int64_t contact_count,
    double delta_seconds, int64_t iterations,
    double gravity_x, double gravity_y, double gravity_z);
DME_NEXLANG_API int64_t dme_auto_rig_f32(
    dme_nexlang_buffer *vertices, int64_t vertex_count,
    dme_nexlang_buffer *nodes, dme_nexlang_buffer *beams,
    dme_nexlang_buffer *vertex_map, dme_nexlang_buffer *summary);

#ifdef __cplusplus
}
#endif

#endif
