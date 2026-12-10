#include <stdint.h>
#define UART0_DR   (*(volatile uint32_t *)0x4000C000)
#define UART0_FR   (*(volatile uint32_t *)0x4000C018)
#define UART_FR_TXFF (1U << 5)
static void uart_putc(char c) {
    while (UART0_FR & UART_FR_TXFF) {}
    UART0_DR = (uint32_t)c;
}
static void uart_puts(const char *s) {
    while (*s) {
        uart_putc(*s++);
    }
}
static void uart_print_int(int val) {
    char buf[12];
    int i = 0;
    if (val == 0) {
        uart_putc('0');
        return;
    }
    if (val < 0) {
        uart_putc('-');
        val = -val;
    }
    while (val > 0) {
        buf[i++] = (char)('0' + (val % 10));
        val /= 10;
    }
    while (i > 0) {
        uart_putc(buf[--i]);
    }
}
// Simulated ADC temperature readings (in Celsius)
static const int sensor_stream[] = {42, 58, 74, 88, 95};
static const int SAFETY_LIMIT_C = 85;
int main(void) {
    uart_puts("BOOT:OK\n");
    int count = (int)(sizeof(sensor_stream) / sizeof(sensor_stream[0]));
    for (int i = 0; i < count; i++) {
        int temp = sensor_stream[i];
        uart_puts("TELEMETRY:TEMP=");
        uart_print_int(temp);
        if (temp >= SAFETY_LIMIT_C) {
            uart_puts(":FAULT=OVER_TEMP_SHUTDOWN\n");
            break; // Immediately halt actuator loop on thermal fault
        } else {
            uart_puts(":STATE=NOMINAL\n");
        }
    }
    uart_puts("HALT:SAFE\n");
    return 0;
}