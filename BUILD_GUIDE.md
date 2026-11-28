# 🏗️ Build Guide — earth Kernel

All compilation happens in **GitHub Actions**. No PC is required; a phone with
Termux and a browser is enough.

---

## 🧭 The two workflows

| | Stable | SUSFS experimental |
|---|---|---|
| File | `.github/workflows/blank.yml` | `.github/workflows/susfs.yml` |
| Trigger | push to `main` + manual | **manual only** (`workflow_dispatch`) |
| Ignored paths | `**.md`, `tools/**` | — |
| Output ZIP | `Earth-Lineage24-KSUNext.zip` | `Earth-Lineage24-KSUNext-SUSFS-EXPERIMENTAL.zip` |
| Release tag | `earth-stable-<run_number>` | `earth-susfs-<run_number>` |
| Release type | normal | **pre-release** |
| SUSFS | ❌ none | ✅ v1.5.5 |

🔒 **Isolation guarantee:** the SUSFS workflow is never triggered by a push, so
experimental code cannot silently enter a stable release.

---

## ▶️ Running a build from your phone

### Stable
Any push to `main` that touches the workflow or `scripts/` starts a build.
Doc-only and `tools/`-only changes do **not**.

To run manually: **Actions → Build earth Kernel … → Run workflow**.

### SUSFS experimental
**Actions → SUSFS experimental build → Run workflow.** It never runs on its own.

### With `gh` in Termux
```bash
gh workflow run blank.yml --ref main
gh workflow run susfs.yml --ref main
gh run list --limit 5
gh run watch <run-id>
```

> ⚠️ A brand-new workflow file returns **404** from `gh workflow run` until it
> exists on the default branch.

---

## 🔬 Pipeline stages

```
1. Install Dependencies      bc bison flex libssl-dev libelf-dev dwarves
                             zip python3 cpio wget git clang lld llvm
2. Clone & Patch Kernel      LineageOS earth @ lineage-24.0
                             KernelSU-Next @ legacy → drivers/kernelsu
                             path_umount backport into fs/namespace.c
                             [SUSFS only] scripts/port_susfs.py
                             append validated config to earth_defconfig
3. Setup GCC Binutils        aarch64 + arm GCC 4.9 prebuilts (binutils only)
4. Compile Kernel            make Image.gz-dtb, clang + lld, arm64
5. Verify                    image, AArch64, configs, string values, symbols
6. Package AnyKernel3        locked to earth / aether
7. Upload Artifact           actions/upload-artifact@v7
8. Publish Release           gh release create (+ --prerelease for SUSFS)
```

### Compiler invocation
```
CC=clang  LD=ld.lld  AR=llvm-ar  NM=llvm-nm
OBJCOPY=llvm-objcopy  OBJDUMP=llvm-objdump  STRIP=llvm-strip
CLANG_TRIPLE=aarch64-linux-gnu-
CROSS_COMPILE=aarch64-linux-android-
CROSS_COMPILE_ARM32=arm-linux-androideabi-
KCFLAGS="-Wno-error"
```

`-Wno-error` is required: the MTK vendor tree emits many warnings and `-Werror`
would make the build impossible. ⚠️ Warning **counts are not yet reported** —
tracked as [KI-010](KNOWN_ISSUES.md). No fix is scheduled.

---

## ✅ What verification actually asserts

| Check | Fails the build? |
|---|---|
| `Image.gz-dtb` exists and is non-empty | ✅ |
| `out/vmlinux` is **AArch64** | ✅ |
| Every requested `=y` symbol is `=y` in `out/.config` | ✅ |
| Every requested **string/numeric** value matches | ✅ |
| `path_umount`, `ksu_handle_execveat`, `ksu_handle_faccessat`, `ksu_handle_vfs_read`, `ksu_handle_sys_reboot`, `wg_socket_init` in `System.map` | ✅ |
| SUSFS builds additionally: `susfs_init`, `susfs_is_current_ksu_domain`, `susfs_is_current_zygote_domain`, `ksu_try_umount`, `susfs_try_umount` | ✅ |
| ZIP contains `Image.gz-dtb` | ✅ |
| Device names are `earth` / `aether` | ✅ |

**String verification was added after the BBR bug**: the verifier previously
matched only `=y` lines, so `CONFIG_DEFAULT_TCP_CONG="bbr"` being silently
overridden by `DEFAULT_CUBIC` went unnoticed for several releases.

Verification is scoped to `/tmp/requested-config.txt` — only options we ask for.
Checking the whole defconfig produced false failures on stock symbols Kconfig
legitimately drops.

---

## 🧪 Validating config changes without compiling

This is how every option in this project was checked **before** building. It runs
in seconds and needs no toolchain.

```bash
pip install kconfiglib
# fetch the source tree (tarball is faster than a clone)
curl -L "https://codeload.github.com/LineageOS/android_kernel_xiaomi_earth/tar.gz/refs/heads/lineage-24.0" -o k.tgz
mkdir k && tar xzf k.tgz -C k --strip-components=1
cd k
cat arch/arm64/configs/earth_defconfig /path/to/your-options.txt > .config
CC=gcc ARCH=arm64 SRCARCH=arm64 KERNELVERSION=4.19.325 srctree=. \
  python3 -c "import kconfiglib; k=kconfiglib.Kconfig('Kconfig'); \
              k.load_config('.config'); k.write_config('resolved.config')"
grep -E '^CONFIG_(YOUR_OPTION)=' resolved.config
```

| Gotcha | Detail |
|---|---|
| **`CC` must be set** | Otherwise `scripts/Kconfig.include` fails its assembler probe |
| **clang-only symbols** | `LTO_CLANG`, `CFI_CLANG`, `SHADOW_CALL_STACK` resolve `n` under gcc; they need `CC_IS_CLANG && LD_IS_LLD` |
| **KSU symbols absent** | KernelSU-Next is cloned only in CI, so `KSU*` do not exist in a bare tree |
| **Promptless symbols** | e.g. `DEFAULT_TCP_CONG`, `NFT_FIB` — cannot be set directly; select their parent |
| **Hidden `select`s** | e.g. `ZSMALLOC_STAT` **selects `DEBUG_FS`**. Always diff the *whole* resolved config, not just your option |

**Recommended method:** resolve the baseline, then resolve baseline + one
candidate, and diff. That reveals side effects per feature. See
[KERNEL_CONFIG.md](KERNEL_CONFIG.md) for the observed results.

---

## 📦 Artifacts produced

| File | Contents |
|---|---|
| `Earth-Lineage24-KSUNext[-SUSFS-EXPERIMENTAL].zip` | AnyKernel3 flashable package |
| `REVISIONS.txt` | kernel/KSU SHAs, build UTC; SUSFS also records `susfs_version`, `susfs_remote`, `susfs_sha`, `sus_su` |
| `build-config.txt` | the complete `.config` actually built |

Release assets are public — **no GitHub sign-in**. Actions artifacts require
sign-in and expire after 90 days, which is why releases are used for distribution.

---

## 📦 Installer (AnyKernel3) settings — now asserted

AnyKernel3 ships **Galaxy Nexus example values**. Every one of these must be
overridden or the ZIP aborts on flash. The package step now hard-asserts them.

| Setting | Upstream example | What we set | Why |
|---|---|---|---|
| `BLOCK` | `/dev/block/platform/omap/omap_hsmmc.0/by-name/boot` | **`boot;`** | An absolute path takes `ak3-core.sh`'s `/dev/*` branch and aborts on MT6768. A token reaches the `by-name` search. |
| `IS_SLOT_DEVICE` | `0` | **`auto;`** | earth is A/B (`CONFIG_MTK_AB_OTA_UPDATER=y`); `auto` also works on non-A/B. |
| `kernel.string` | `ExampleKernel by osm0sis…` | real kernel name | shown in recovery |
| `device.name1/2` | `maguro` / `toro` | `earth` / `aether` | device lock |
| install section | `init.rc` / `init.tuna.rc` / `fstab.tuna` patching | **`dump_boot; write_boot;`** | kernel-only; `ak3-core.sh:330` auto-detects `Image.gz-dtb` |

> ⚠️ These are **UPPERCASE** shell variables since AnyKernel3 `ad53675d`
> (2024-05-09). Grepping lowercase `block=` / `is_slot_device=` silently matches
> nothing — that is exactly how the broken installer went unnoticed. See
> [KI-013](KNOWN_ISSUES.md).

`supported.versions` is intentionally left empty: it reads `/system/build.prop`,
and an unreachable file would abort a *valid* install. Device lock is enough.

---

## 🚧 Current CI limitations (open, no fix scheduled)

> Phase B addressed these briefly and was then **reverted** on 2026-11-27, so
> all of them still apply.

| Issue | Tracking |
|---|---|
| clang version unpinned | [KI-007](KNOWN_ISSUES.md) |
| GCC toolchain cloned from `-b master` | KI-007 |
| No ccache — full ~17 min rebuild each time | KI-008 |
| No `timeout-minutes` / `concurrency` | KI-009 |
| Warning counts not reported | KI-010 |
| No SHA256 checksums | KI-011 |

---

## 🩺 When a build fails

The workflow extracts real compiler diagnostics into GitHub annotations:
`error:`, `fatal error`, `undefined symbol`, `undefined reference`,
`duplicate symbol`, `No rule to make target`, plus the log tail.

**Procedure:** read the annotation → find the root cause → fix the cause → add a
check so it cannot recur → rebuild. Never retry blindly and never hide the error.

Historical post-mortems: [changelog/BUILD-LEDGER.md](changelog/BUILD-LEDGER.md).

---

## 🔗 Related

[KERNEL_CONFIG.md](KERNEL_CONFIG.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [changelog/BUILD-LEDGER.md](changelog/BUILD-LEDGER.md)
