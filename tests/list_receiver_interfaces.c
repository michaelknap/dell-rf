#include "dell_rf.h"

#include <stdio.h>

int main(void) {
    size_t count;
    const struct drf_receiver_model *models = drf_receiver_models(&count);
    for (size_t i = 0; i < count; i++)
        printf("%04x:%04x/%02x\n", models[i].vid, models[i].pid,
               DRF_MANAGEMENT_INTERFACE);
    return 0;
}
