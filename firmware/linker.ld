MEMORY
{
  FLASH (rx) : ORIGIN = 0x00000000, LENGTH = 256K
  SRAM (rwx) : ORIGIN = 0x20000000, LENGTH = 64K
}
SECTIONS
{
  .text : {
    KEEP(*(.isr_vector))
    *(.text*)
    *(.rodata*)
  } > FLASH
  .data : {
    *(.data*)
  } > SRAM AT > FLASH
  .bss : {
    *(.bss*)
  } > SRAM
  _estack = ORIGIN(SRAM) + LENGTH(SRAM);
}