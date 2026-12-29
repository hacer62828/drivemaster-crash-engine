#ifndef DRIVEMASTER_NEXLANG_KERNEL_ABI_H
#define DRIVEMASTER_NEXLANG_KERNEL_ABI_H

/*
 * Experimental packed-buffer ABI emitted by the NexLang Stage 0 Linux x86-64
 * shared-library backend.
 *
 * This is deliberately separate from dme_abi.h. It is not the full opaque
 * world/vehicle/events ABI. Callers own every buffer and retain it for the
 * duration of each call. Every pointer and count must be valid.
 */

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define DME_KERNEL_ABI_VERSION 1

typedef struct dme_kernel_node {
    float x;
    float y;
    float z;
    float inverse_mass;
} dme_kernel_node;

typedef struct dme_kernel_beam {
    uint32_t node_a;
    uint32_t node_b;
    float rest_length;
    float stiffness;
    float yield_strain;
    float break_strain;
    float damage_rate;
    float damage;
    uint32_t broken;
    float peak_strain;
} dme_kernel_beam;

typedef struct dme_kernel_world_step {
    dme_kernel_node *nodes;
    int64_t node_count;
    float *velocities; /* xyz f32, 12 bytes per node */
    dme_kernel_beam *beams;
    int64_t beam_count;
    const float *contacts; /* 11 f32 values, 44 bytes per contact */
    int64_t contact_count;
    const float *delta_seconds; /* one f32 */
    int64_t iterations;
    float gravity_x;
    float gravity_y;
    float gravity_z;
} dme_kernel_world_step;

/* All functions return int64_t status/count values. Zero is success for
 * single-record operations; negative values are kernel validation errors. */

int64_t dme_kernel_abi_version(void);
int64_t dme_kernel_version(void);

/* Input: 15 f64 or f32 values. Output: six f64 or f32 values.
 * Output order: strain, correction, A-x delta, B-x delta, damage, broken. */
int64_t dme_beam_solve(const double *input, double *output);
int64_t dme_beam_solve_f32(const float *input, float *output);

/* Mutates node positions and beam damage/broken/peak-strain fields. */
int64_t dme_solve_beam_batch(
    dme_kernel_node *nodes, int64_t node_count,
    dme_kernel_beam *beams, int64_t beam_count,
    const float *delta_seconds, int64_t iterations
);

/* Contact layout: point xyz, normal xyz, relative velocity xyz,
 * impulse magnitude, influence radius (11 x f32). */
int64_t dme_apply_contact(
    dme_kernel_node *nodes, float *velocities,
    int64_t node_count, const float *contact
);

/* Runs contacts, gravity integration and the iterative beam pass once. */
int64_t dme_step_world(dme_kernel_world_step *world);

#ifdef __cplusplus
}
#endif

#if defined(__STDC_VERSION__) && __STDC_VERSION__ >= 201112L
_Static_assert(sizeof(dme_kernel_node) == 16, "dme_kernel_node must be 16 bytes");
_Static_assert(sizeof(dme_kernel_beam) == 40, "dme_kernel_beam must be 40 bytes");
_Static_assert(sizeof(dme_kernel_world_step) == 88, "dme_kernel_world_step must be 88 bytes on 64-bit targets");
#endif

#endif
