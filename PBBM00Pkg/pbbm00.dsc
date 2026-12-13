[Defines]
  PLATFORM_NAME                  = pbbm00
  PLATFORM_GUID                  = 46C894EF-42BB-4A30-B89F-4286311B0874
  PLATFORM_VERSION               = 0.1
  DSC_SPECIFICATION              = 0x00010019
  OUTPUT_DIRECTORY               = Build/$(PLATFORM_NAME)
  SUPPORTED_ARCHITECTURES        = AARCH64
  BUILD_TARGETS                  = DEBUG|RELEASE
  SKUID_IDENTIFIER               = DEFAULT
  FLASH_DEFINITION               = PBBM00Pkg/pbbm00.fdf
  DEVICE_DXE_FV_COMPONENTS       = PBBM00Pkg/pbbm00.fdf.inc

[PcdsFixedAtBuild.common]
  gArmTokenSpaceGuid.PcdSystemMemoryBase|0x40000000
  gArmTokenSpaceGuid.PcdSystemMemorySize|0x100000000 # 4GB
  gArmTokenSpaceGuid.PcdCpuVectorBaseAddress|0x40C40000
  gEmbeddedTokenSpaceGuid.PcdPrePiStackBase|0x40C00000
  gEmbeddedTokenSpaceGuid.PcdPrePiStackSize|0x00040000
  gMediaTekTokenSpaceGuid.PcdUefiMemPoolBase|0x40C50000
  gMediaTekTokenSpaceGuid.PcdUefiMemPoolSize|0x075b0000

  # Simple Framebuffer
  gMediaTekTokenSpaceGuid.PcdMipiFrameBufferWidth|1080
  gMediaTekTokenSpaceGuid.PcdMipiFrameBufferHeight|2340
# WARNING: framebuffer address below is T1100's value, NOT verified for A7x
  #          (fill from: adb shell su -c "dmesg | grep -i mtkfb")
    gMediaTekTokenSpaceGuid.PcdMipiFrameBufferAddress|0x5e605000

[LibraryClasses]
  PlatformMemoryMapLib|PBBM00Pkg/Library/PlatformMemoryMapLib/PlatformMemoryMapLib.inf

!include Silicon/MediaTek/MT8183Pkg/MT8183.dsc
