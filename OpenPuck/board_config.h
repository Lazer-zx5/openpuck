#pragma once

#if defined(OPK_BOARD_MDBT50Q_CX_40)
// The staged updater rewrites an Adafruit-format bootloader settings page.
#define OPK_HAS_ADAFRUIT_DFU 0
#else
#define OPK_HAS_ADAFRUIT_DFU 1
#endif

// First flash address of the application. The MBR/SoftDevice forwards the vector table here, so it is fixed by
// the SoftDevice the board's bootloader shipped with: S140 6.1.1 (Pro Micro / Feather) ends at 0x26000,
// S140 7.3.0 (Seeed XIAO nRF52840 factory and Adafruit XIAO bootloaders) ends at 0x27000. Must match the
// FLASH ORIGIN of the linker script the build uses (boards/xiao_nrf52840/ for the XIAO).
#if defined(OPK_BOARD_XIAO_NRF52840)
#define OPK_APP_BASE 0x27000UL
#else
#define OPK_APP_BASE 0x26000UL
#endif
