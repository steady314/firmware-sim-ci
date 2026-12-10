# Automated Embedded Firmware CI/CD & QEMU Simulation Testbench
Zero-hardware continuous integration pipeline for ARM Cortex-M firmware. Compiles bare-metal C with strict warning enforcement, boots the binary inside headless QEMU, and validates peripheral UART telemetry and safety fault-trip invariants on every pull request.
## Pipeline Architecture
```text
Git Push / PR ──► ARM GCC Cross-Compile (-Werror) ──► Headless QEMU Cortex-M3 ──► Python HIL Assertions