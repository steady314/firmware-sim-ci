#include <stdint.h>
extern uint32_t _estack;
extern int main(void);
void Reset_Handler(void) {
    main();
    while (1) {}
}
__attribute__((section(".isr_vector")))
const uint32_t vector_table[] = {
    (uint32_t)&_estack,
    (uint32_t)Reset_Handler,
};