# 云端编译（不需要本机装任何编译工具）

> 适用：你只有安卓手机 + Windows 电脑，没有 Linux、没有 VS、没有管理员权限。
> 用 GitHub Actions 的免费 Ubuntu 机器编译，编完下载 `boot-PBBM00.img`。

## 一、你需要什么

- 一个 **GitHub 账号**（免费）
- 能打开 github.com 的网络（本机目前 `github.com` 可访问）

## 二、怎么用（全在网页上点）

1. 打开 <https://github.com/new>，建一个仓库（例如 `a7x-uefi`），**Private 或 Public 都行**
2. 在仓库页点 **Add file → Upload files**
3. 把本目录（`cloud-build/`）里的**所有内容**拖进去：
   - `.github/workflows/build.yml`
   - `PBBM00Pkg/`
   - `payload/`
   - `tools/`
4. 点 **Commit changes**
5. 进入 **Actions** 标签页 → 左侧 `build-pbbm00-uefi` → 点 **Run workflow**
6. 等 20–40 分钟（第一次要下载 edk2 并全量编译）
7. 编完后在该次运行页面底部 **Artifacts** 下载 **`pbbm00-uefi`**，里面就是：
   - `boot-PBBM00.img`（要刷的）
   - `fd.shimmed.gz`（中间产物）

## 三、拿到 boot-PBBM00.img 之后

在电脑上（仓库根目录）：

```powershell
.\tools\preflight.ps1 -Image .\boot-PBBM00.img
.\tools\flash-uefi.ps1 -Image .\boot-PBBM00.img -Apply
```

或手机上用 root 直接 dd：

```bash
su -c "dd if=boot-PBBM00.img of=/dev/block/by-name/recovery bs=4096 && sync"
```

## 四、常见失败

| 现象 | 原因/处理 |
|---|---|
| `git clone` 失败 | Actions 机器访问 GitHub 正常；若仓库是 Private 也没关系 |
| `BootShim build failed` | 缺 `aarch64-linux-gnu-gcc`；workflow 里已装 `gcc-aarch64-linux-gnu`，若仍失败看日志 |
| `AcpiTables.inf not found` | 本包没有 ACPI，L1 不需要；L2/L3 才需要（docs/17 附近有说明） |
| 编出的 boot.img 黑屏 | 看 docs/15 调试指南（framebuffer 地址已确认 `0x5E605000`） |

## 五、注意

- 原厂 `boot.img` 是 **header v1 + dtb 追加在 kernel 后**，workflow 已按此布局打包
- 这个 workflow 用 **T1100 占位 dtb**（`payload/pbbm00.dtb`）。有真机 dtb 时，替换该文件即可
- 编译的是 **L1 目标**（UEFI Shell/UiApp）；Windows 存储驱动问题与编译无关
- 仓库里不要放 `backup/` 等私密 dump
