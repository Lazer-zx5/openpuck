/* Seeed XIAO nRF52840 (and Sense): the core's nrf52840_s140_v6.ld with FLASH moved past S140 7.3.0.
 *
 * The XIAO's UF2 bootloader (Seeed 0.6.1 factory, or Adafruit 0.8+ xiao_nrf52840_ble*) ships S140 7.3.0,
 * which ends at 0x27000; S140 6.1.1 ends at 0x26000. The MBR/SoftDevice forwards the vector table to the
 * first address after the SoftDevice, so an image linked at 0x26000 never boots on a XIAO.
 * Keep ORIGIN in step with OPK_APP_BASE in OpenPuck/board_config.h. OpenPuck never enables the SoftDevice,
 * so RAM keeps the core's layout. nrf52_common.ld comes from the core (-L{build.core.path}/linker). */

SEARCH_DIR(.)
GROUP(-lgcc -lc -lnosys)

MEMORY
{
  FLASH (rx)     : ORIGIN = 0x27000, LENGTH = 0xED000 - 0x27000
  RAM (rwx) :  ORIGIN = 0x20006000, LENGTH = 0x20040000 - 0x20006000
}

SECTIONS
{
  . = ALIGN(4);
  .svc_data :
  {
    PROVIDE(__start_svc_data = .);
    KEEP(*(.svc_data))
    PROVIDE(__stop_svc_data = .);
  } > RAM

  .fs_data :
  {
    PROVIDE(__start_fs_data = .);
    KEEP(*(.fs_data))
    PROVIDE(__stop_fs_data = .);
  } > RAM
} INSERT AFTER .data;

INCLUDE "nrf52_common.ld"
