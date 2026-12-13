# PBBM00Pkg 待办

> 由 scaffold-woa.ps1 生成。**不是能直接编译的成品**，四处参数必须换成 A7x 的。

## 1. Framebuffer（决定 L1 能否出画面）
- [ ] `pbbm00.dsc` 里 `PcdMipiFrameBufferAddress` / `Width` / `Height` / stride / 像素格式
- [ ] 数据来源：`python tools\dtb.py` 跑 A7x 的 dtb；或 `adb shell su -c "dmesg | grep -i mtkfb"`
- [x] A7x 值已确认：地址 0x5E605000、1080x2340（OPPO dts oppo6771_18311）

## 2. Device Tree Blob
- [ ] 用 A7x 真实的 `pbbm00.dtb` 覆盖 `Blob\pbbm00.dtb`
- [ ] `python tools\bootimg-unpack.py backup\boot.img -o woa\out\a7x-boot` 取 dtb
- [ ] 与 T1100 的 dtb 逐节点 diff（重点 memory / mtkfb / dsi / msdc / i2c / usb）

## 3. eMMC（msdc）
- [ ] 基址/中断：T1100 为 0x11230000、IRQ 0x4d（同 SoC，先照抄，A7x 复核）
- [ ] **关键问题**：MTK msdc 是否 SDHCI 兼容？不兼容则 Windows 认不到盘（L3 必死）

## 4. ACPI（Windows 必需）
- [ ] 若用 -Base T1100：本包没有 AcpiTables，要参考 `-Base MT6765` 生成物里的 Dsdt/Fadt/Gtdt/Madt/Spcr
- [ ] 或直接从 `edk2-platforms` 其他 ARM 平台借模板，改地址/中断
- [ ] GIC / generic timer / UART0(0x11002000, 921600) / XHCI / I2C0(0x11007000)

## 其他
- [ ] `PlatformBuild.py` 的 `PackagesSupported`、`Scopes`
- [ ] DRAM：`PcdSystemMemoryBase=0x40000000`，大小按 A7x 4GB
- [ ] 编译产物 → `tools\woa-bootimg.ps1` 打包 → 刷 recovery 试跑