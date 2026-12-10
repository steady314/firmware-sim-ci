import subprocess
import sys
def run_cmd(cmd: list[str], timeout: int = 10) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return -1, out, "TIMEOUT"
def main():
    print("[1/3] Compiling bare-metal ARM Cortex-M3 firmware...")
    build_cmd = [
        "arm-none-eabi-gcc",
        "-mcpu=cortex-m3",
        "-mthumb",
        "-O2",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-nostdlib",
        "-T", "firmware/linker.ld",
        "firmware/startup.c",
        "firmware/main.c",
        "-o", "firmware.elf",
    ]
    rc, _, err = run_cmd(build_cmd)
    if rc != 0:
        print(f"BUILD FAILED:\n{err}", file=sys.stderr)
        sys.exit(1)
    print("      Build clean (0 warnings).")
    print("[2/3] Booting firmware.elf inside headless QEMU (lm3s6965evb)...")
    qemu_cmd = [
        "qemu-system-arm",
        "-M", "lm3s6965evb",
        "-nographic",
        "-kernel", "firmware.elf",
    ]
    # Firmware loops in Reset_Handler after main() returns, so QEMU runs until timeout (2s)
    _, uart_log, _ = run_cmd(qemu_cmd, timeout=2)
    lines = [line.strip() for line in uart_log.splitlines() if line.strip()]
    for line in lines:
        print(f"      UART >> {line}")
    print("[3/3] Verifying Hardware-in-the-Loop (HIL) assertions...")
    assert "BOOT:OK" in lines, "Missing firmware boot signature!"
    assert "TELEMETRY:TEMP=74:STATE=NOMINAL" in lines, "Nominal telemetry check failed!"
    assert "TELEMETRY:TEMP=88:FAULT=OVER_TEMP_SHUTDOWN" in lines, "Thermal fault trip failed at 88C!"
    assert not any("TEMP=95" in line for line in lines), "CRITICAL: Actuator continued running past thermal fault!"
    assert "HALT:SAFE" in lines, "Firmware failed to enter safe halt state!"
    print("\nALL HIL SIMULATION CHECKS PASSED (5/5).")
if __name__ == "__main__":
    main()