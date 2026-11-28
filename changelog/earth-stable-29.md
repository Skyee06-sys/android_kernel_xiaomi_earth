# 🚀 earth-stable-29

[![Release](https://img.shields.io/badge/release-stable-success)](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-stable-29)
![Kernel](https://img.shields.io/badge/kernel-4.19.325-blue)
![No SUSFS](https://img.shields.io/badge/SUSFS-not%20included-lightgrey)

**The recommended daily-driver build.** No SUSFS — root only, maximum stability.

**This is the first flashable ZIP of this line.** The installer bug that made
every earlier release abort in recovery is fixed here.

| | |
|---|---|
| 📦 **Release** | <https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-stable-29> |
| 🏗️ **CI run** | [#29 · 46193514983](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/runs/46193514983) — ✅ success, **0 annotations** |
| 📏 **ZIP size** | 17,295,426 B |
| 📄 **`build-config.txt`** | 151,427 B — identical to `earth-stable-22` |
| 🔢 **Requested options** | 147 (unchanged) |
| 📅 **Built** | 2026-11-27 |
| 📥 **Flash** | `Earth-Lineage24-KSUNext.zip` |

---

## 🎯 Target device & ROM

| | |
|---|---|
| Device | **Redmi 12C / POCO C55** (`earth` / `aether`) |
| SoC | MediaTek **MT6768** / Helio G85, arm64 |
| Kernel | Linux **4.19.325** |
| Source | LineageOS `android_kernel_xiaomi_earth` @ `lineage-24.0` |
| ROM | **LineageOS 24.0 / Android 17**, or AOSP ROMs on that same base |
| Root | KernelSU-Next `legacy`, manual hooks |

🔴 **Not for stock MIUI or cross-device port ROMs.**

---

## 🔧 What changed vs `earth-stable-22`

**Only the installer. The kernel configuration is unchanged** — 147 requested
options, and `build-config.txt` is byte-for-byte the same size (151,427 B).

| Setting | Before | Now |
|---|---|---|
| `BLOCK` | `/dev/block/platform/omap/omap_hsmmc.0/by-name/boot;` | **`boot;`** |
| `IS_SLOT_DEVICE` | `0` (wrong — earth is A/B) | **`auto;`** |
| `kernel.string` | `ExampleKernel by osm0sis @ xda-developers` | real kernel name |
| Install section | Galaxy Nexus ramdisk patching (`init.tuna.rc`, `fstab.tuna`) | **`dump_boot; write_boot;`** |

Earlier ZIPs aborted with:

```
Unable to determine /dev/block/platform/omap/omap_hsmmc.0/by-name/boot partition. Aborting...
```

That abort happened while sourcing `ak3-core.sh`, **before any write** — so it was
harmless, but nothing was installed. Full root-cause analysis:
[KI-013](../KNOWN_ISSUES.md) and post-mortem 9 in
[BUILD-LEDGER.md](BUILD-LEDGER.md).

CI now **hard-asserts** every one of these settings and fails the build if any is
wrong, so this cannot silently regress.

---

## ⚠️ Not boot-tested

Compilation, configuration verification and `System.map` symbol checks all
passed. **None of that proves the kernel boots or behaves correctly on hardware.**
[KI-001](../KNOWN_ISSUES.md) is still open.

Before flashing:

1. Back up your **boot** partition (earth is A/B — this writes the active slot).
2. Keep your **ROM ZIP** on the device so you can restore.
3. Know how to reach recovery / fastboot.

See [INSTALLATION.md](../INSTALLATION.md).
