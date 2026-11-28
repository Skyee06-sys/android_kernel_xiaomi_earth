# 🧪 earth-susfs-10

[![Release](https://img.shields.io/badge/release-SUSFS-orange)](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-susfs-10)
![Kernel](https://img.shields.io/badge/kernel-4.19.325-blue)
![SUSFS](https://img.shields.io/badge/SUSFS-v1.5.5-orange)

Everything in stable **plus SUSFS v1.5.5** for root hiding. Pre-release, manual dispatch only.

**This is the first flashable ZIP of this line.** The installer bug that made
every earlier release abort in recovery is fixed here.

| | |
|---|---|
| 📦 **Release** | <https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-susfs-10> |
| 🏗️ **CI run** | [#10 · 46193517165](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/runs/46193517165) — ✅ success, **0 annotations** |
| 📏 **ZIP size** | 17,305,887 B |
| 📄 **`build-config.txt`** | 152,043 B — identical to `earth-susfs-5` |
| 🔢 **Requested options** | 163 (unchanged) |
| 📅 **Built** | 2026-11-27 |
| 📥 **Flash** | `Earth-Lineage24-KSUNext-SUSFS-EXPERIMENTAL.zip` |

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

## 🔧 What changed vs `earth-susfs-5`

**Only the installer. The kernel configuration is unchanged** — 163 requested
options, and `build-config.txt` is byte-for-byte the same size (152,043 B).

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

## 🧩 Required module

Install **`sidex15/susfs4ksu-module` `v1.5.2+_R28`** (`ksu_module_susfs_1.5.2+.zip`)
in the KernelSU-Next app after flashing. The kernel-side SUSFS is v1.5.5, which
satisfies the module's 1.5.2+ floor.

These toggles are **inert** in R28 on this kernel: magic mount, overlayfs,
`sus_su`, `avc_log_spoofing`, `emulate_vold_app_data`. See
[KI-004](../KNOWN_ISSUES.md) and [SUSFS_USAGE_GUIDE.md](../SUSFS_USAGE_GUIDE.md).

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
