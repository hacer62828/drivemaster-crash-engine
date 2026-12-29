#include "dme_kernel_abi.h"

#include <stddef.h>

_Static_assert(offsetof(dme_kernel_node, inverse_mass) == 12, "node layout mismatch");
_Static_assert(offsetof(dme_kernel_beam, peak_strain) == 36, "beam layout mismatch");
_Static_assert(offsetof(dme_kernel_world_step, gravity_x) == 72, "world descriptor layout mismatch");
_Static_assert(offsetof(dme_kernel_world_step, gravity_z) == 80, "world descriptor layout mismatch");

int main(void) {
    return DME_KERNEL_ABI_VERSION == 1 ? 0 : 1;
}
