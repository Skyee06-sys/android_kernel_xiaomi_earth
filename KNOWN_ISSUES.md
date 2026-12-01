# 🐞 Known Issues — earth Kernel

Real, currently-open limitations. Problems that have been resolved are kept in
the **Recently fixed** section below, with their root cause and the build that
fixed them.

**Status vocabulary:** `Open` · `By design` · `Unsupported` · `Fixed in <build>`

---

## 🔴 Open — affecting users

### KI-001 · No on-device boot verification

| | |
|---|---|
| **Status** | **Open** |
| **Affects** | Every build, every ROM |
| **Detail** | CI proves compilation, ARM64 image, requested configs in the final `.config`, and required symbols in `System.map`. It cannot prove the kernel boots, nor any performance, battery or thermal behaviour. |
| **Mitigation** | Back up **Boot + DTBO** before flashing. Flash **stable** first. Run `tools/verify_device.sh` and check WiFi, camera, charging, fingerprint, calls. |
| **Why not closed** | Requires physical device testing, which has not been done. Note that until KI-013 was fixed the ZIPs could not even be installed, so flashing had never been attempted. |

### KI-002 · NFS / NFSD cannot be enabled

| | |
|---|---|
| **Status** | **Unsupported** (tree defect) |
| **Evidence** | `fs/nfs/client.c:625` assigns `rpc_clnt.cl_softerr`; `include/linux/sunrpc/clnt.h` in this tree has no such member → `fs/nfs/client.o` fails to compile |
| **Discovered** | Build **#13** failed |
| **Workaround** | Use **CIFS/SMB** (enabled) for network shares |
| **Real fix** | A SUNRPC backport — invasive, deliberately out of scope for a stability-first release |

### KI-003 · SUSFS hides nothing without the userspace module

| | |
|---|---|
| **Status** | **By design** |
| **Detail** | The kernel provides the mechanism; the hide-list comes from userspace. Without `sidex15/susfs4ksu-module`, SUSFS initialises with an empty list. |
| **Fix** | Install the module via the manager, then **reboot** (mandatory) |
| **Verify** | `su -c "dmesg \| grep -i susfs"` |

### KI-004 · Three SUSFS module knobs do nothing here

| Knob | Status | Evidence |
|---|---|---|
| `sus_su` / `sus_su_active` | **Unsupported** | `CONFIG_KSU_SUSFS_SUS_SU=n`; needs kprobes on a non-GKI kernel |
| `avc_log_spoofing` | **Unsupported** | Absent from SUSFS v1.5.5 kernel-4.19 source |
| `emulate_vold_app_data` | **Unsupported** | Absent from SUSFS v1.5.5 kernel-4.19 source |

The module exposes these toggles regardless of kernel support. **Leave them off.**

### KI-005 · Play Integrity hardware attestation is not defeated

| | |
|---|---|
| **Status** | **By design / out of scope** |
| **Detail** | SUSFS hides root artefacts from apps. Hardware-backed attestation is a separate mechanism that no hiding configuration addresses. |

### KI-006 · Stock MIUI and cross-device ports are unsupported

| | |
|---|---|
| **Status** | **Unsupported** |
| **Detail** | This is LineageOS's kernel. MIUI HALs expect Xiaomi-specific kernel interfaces this tree does not provide. Likely symptoms: camera, charging or thermal misbehaviour. |
| **See** | [COMPATIBILITY.md](COMPATIBILITY.md) |

---


---

**Workaround without a rebuild:** the kernel image in those ZIPs is correct; only `anykernel.sh` is wrong. `python3 tools/repack_anykernel_zip.py <zip>` repairs the installer in place (compiles nothing, kernel image copied through byte-for-byte, CI-equivalent assertions). See INSTALLATION.md.

**RESOLVED 2026-11-27 — rebuilt.** `earth-stable-29` (run [46193514983](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/runs/46193514983)) and `earth-susfs-10` (run [46193517165](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/runs/46193517165)) both completed with **0 annotations**, including the package step whose installer assertions are hard failures. `build-config.txt` sizes are identical to the superseded builds (151,427 B / 152,043 B), so the kernel configuration is unchanged — only the installer was fixed.

**KI-001 still applies: neither new build has been booted on hardware.**

## 🟡 Open — build/tooling

### KI-014 · `paths-ignore` misses repo-root config files

| | |
|---|---|
| **Severity** | 🟡 Low — wastes CI minutes, does not affect artifacts |
| **Status** | Open |
| **Affected** | `.github/workflows/blank.yml` trigger filter |

The stable workflow triggers on any push to `main` except:

```yaml
paths-ignore:
  - '**.md'
  - 'tools/**'
```

That covers documentation and tooling, but **not repo-root config files** such as
`.gitignore`, `.editorconfig` or `LICENSE`. Adding `.gitignore` in PR #24 fired
stable run **#30** (`46238861280`) even though no kernel-affecting file changed.
It was **cancelled** before completing and published nothing; `earth-stable-29`
and `earth-susfs-10` are unaffected.

**Fix would be** to add the root config files to `paths-ignore`, or switch to a
positive `paths:` allowlist covering only what actually affects a build. Not done
yet: editing `blank.yml` itself triggers a build, so the change needs a deliberate
dispatch-and-cancel or an accepted build.

**Workaround:** after any merge that touches non-`.md`, non-`tools/` files, check
`gh run list` and cancel an unwanted run with `gh run cancel <id>`.

---


### KI-007 · Toolchain versions are not pinned

| | |
|---|---|
| **Status** | **Open** — no fix scheduled |
| **Evidence** | `apt-get install clang` (unversioned); GCC binutils cloned with `-b master` from `android.googlesource.com` |
| **Impact** | Builds are not reproducible over time; an upstream clang bump can break the build without any repo change |
| **Possible fix** | Pin clang and the toolchain commit — not scheduled |

### KI-008 · No build cache

| | |
|---|---|
| **Status** | **Open** — no fix scheduled |
| **Impact** | Every build is a full ~17-minute compile |
| **Possible fix** | ccache + `actions/cache` — not scheduled |

### KI-009 · No job timeout or concurrency guard

| | |
|---|---|
| **Status** | **Open** — no fix scheduled |
| **Impact** | A hung job can consume the 6-hour default; superseded pushes waste runners |
| **Possible fix** | `timeout-minutes` + `concurrency` with cancel-in-progress — not scheduled |

### KI-010 · Compiler warnings are not surfaced

| | |
|---|---|
| **Status** | **Open** — no fix scheduled |
| **Evidence** | `KCFLAGS="-Wno-error"` |
| **Why it exists** | The MTK vendor tree emits many warnings; `-Werror` would make the build impossible |
| **Problem** | Warning counts are never reported, so a genuine new warning is invisible |
| **Possible fix** | Keep `-Wno-error` but count and report warnings — not scheduled |

### KI-011 · No artifact checksums

| | |
|---|---|
| **Status** | **Open** — no fix scheduled |
| **Impact** | Download integrity cannot be verified |
| **Possible fix** | Publish SHA256 alongside each release asset — not scheduled |

---

## 📋 Latent tree defects — recorded, not patched

### KI-012 · `skmsg.c` use-before-declaration (vendor defect, currently harmless)

| | |
|---|---|
| **Status** | **Latent — not patched.** Harmless in the current configuration. |
| **Severity** | Build-breaking, but **only** if `CONFIG_BPF_STREAM_PARSER=y` |
| **Evidence** | `net/core/skmsg.c`: `sk_psock_strp_read()` at L789 calls `sk_psock_from_strp()` at **L791**, but the definition is at **L812**, with no forward declaration |
| **Compiler output** | `error: implicit declaration of function 'sk_psock_from_strp' [-Werror,-Wimplicit-function-declaration]`, then `incompatible integer to pointer conversion`, then `static declaration … follows non-static declaration`. Plain `-Wno-error` does not undo clang's *default-error* diagnostics. |
| **Why it is invisible today** | The whole block is inside `#if IS_ENABLED(CONFIG_BPF_STREAM_PARSER)`, which this build leaves **off** — the code is never compiled. |
| **Not our bug** | A mis-ordered backport in the LineageOS tree. Upstream `torvalds/linux` **v5.4** defines it at **L681**, *before* its callers (L743/L766), and the function body here is **byte-identical** to upstream. The author added a prototype for `sk_psock_done_strp` (L574) but missed this one. |
| **History** | Phase C2 enabled `BPF_STREAM_PARSER` and hit this. A fix script existed; both were **reverted on 2026-11-27**. |
| **If you ever enable it** | Move the `sk_psock_from_strp()` definition above `sk_psock_strp_read()`, inside the same `#if` region. That is pure code motion and restores upstream ordering. |

> Kept because it is a real finding about the vendor tree, even though the code
> that exposed it was reverted.

---

## 🟢 By design — not bugs

| Item | Reason |
|---|---|
| **`DEBUG_FS=n`** | Deliberate policy. Consequently `ZRAM_MEMORY_TRACKING` and `ZSMALLOC_STAT` are unavailable — the latter **`select DEBUG_FS`** (`mm/Kconfig:617`) and would force it on plus 14 further debug symbols. |
| **No default-qdisc config** | `NET_SCH_DEFAULT` does not exist in 4.19. Set `net.core.default_qdisc` at runtime instead. |
| **No ZRAM compression config** | `ZRAM_DEF_COMP_*` does not exist in 4.19. Choose via `/sys/block/zram0/comp_algorithm`. |
| **`SECURITY_YAMA=n`** | Held off deliberately until KernelSU-Next, debugger and root-tool compatibility is verified. |
| **`MODULE_SIG=n`** | Enabling it auto-generates a signing key per build, breaking reproducibility, and does nothing without `SIG_FORCE`. |
| **SUSFS build is manual-only** | `workflow_dispatch` exclusively, so experimental code can never enter a stable release automatically. |
| **Uclamp granularity is 5** | Stock default, deliberately kept. Raising to 20 was reverted with Phase C1. |

---

## ✅ Recently fixed

| Issue | Fixed in | Root cause |
|---|---|---|
| **BBR was not the default** | `earth-stable-22` / `earth-susfs-5` | `CONFIG_DEFAULT_TCP_CONG` is a promptless string derived from a Kconfig choice; assigning it was silently discarded, so `DEFAULT_CUBIC` won. Fixed with `DEFAULT_BBR=y`; verifier now checks string values. |
| `tc` shaping only half-usable | `earth-stable-22` | Qdiscs existed but no classifiers/actions to feed them |
| SUSFS link failure | SUSFS build #2 | Patch called `susfs_try_umount_all`; v1.5.5 defines `susfs_try_umount` |
| Kernel would not link | early builds | `path_umount()` is a 5.9 API absent from 4.19 — backported |
| Duplicate WireGuard symbols | early builds | earth ships WireGuard in-tree; the compat copy compiled it twice |
| Verifier false failures | build #15 | It checked the whole defconfig including symbols Kconfig legitimately drops |
| **Published ZIPs could not be flashed** | `earth-stable-29` / `earth-susfs-10` | AnyKernel3 example installer settings were never overridden (`BLOCK` = OMAP path, `IS_SLOT_DEVICE=0` on an A/B device). Full analysis in KI-013 below. |


### KI-013 · Published ZIPs abort on flash — AnyKernel3 example settings

| | |
|---|---|
| **Status** | 🟢 **Fixed and shipped** in `earth-stable-29` / `earth-susfs-10` |
| **Severity** | **Critical, now RESOLVED.** `earth-stable-22` / `earth-susfs-5` cannot be installed. **Fixed and rebuilt as `earth-stable-29` / `earth-susfs-10` (built 2026-11-28).** |
| **Symptom** | Recovery aborts: `Unable to determine /dev/block/platform/omap/omap_hsmmc.0/by-name/boot partition. Aborting...` |
| **Root cause 1** | `anykernel.sh:32` ships the Galaxy Nexus example `BLOCK=/dev/block/platform/omap/...`. `ak3-core.sh:941` matches `case $BLOCK in /dev/*)`, takes the absolute-path branch, finds nothing on MT6768, and aborts at `:991`. The MTK `by-name` search (`:972-979`) lives in the `*)` branch and is never reached. |
| **Root cause 2** | `anykernel.sh:33` `IS_SLOT_DEVICE=0`, but earth is A/B (`earth_defconfig:220 CONFIG_MTK_AB_OTA_UPDATER=y`). `ak3-core.sh:882` `case $IS_SLOT_DEVICE in 1|auto)` never runs, so no `_a`/`_b` suffix. |
| **Root cause 3** | The example install section was still active: `backup_file init.rc`, `replace_string init.rc …`, `insert_line init.tuna.rc …`, `patch_fstab fstab.tuna …`. Those files do not exist on earth; each errored, and the `init.rc` edit was unwanted. |
| **Why it hid** | The package check grepped lowercase `^block=` / `^is_slot_device=`. AnyKernel3 `ad53675d` (2024-05-09, *"renamed user set variables"*) made them UPPERCASE, so the pattern matched nothing and `\|\| true` swallowed it. |
| **Fix** | `BLOCK=boot;`, `IS_SLOT_DEVICE=auto;`, real `kernel.string`, and the install section reduced to `dump_boot; write_boot;` (ak3-core.sh:330 auto-detects `Image.gz-dtb`). All now **hard-asserted** — a wrong value fails the build. |
| **Not affected** | The compiled kernel image, and the third-party SUSFS module R28. |


---

## 📣 Reporting a new issue

Please include:
1. Build tag (`earth-stable-NN` / `earth-susfs-N`)
2. `uname -r` and `getprop ro.vendor.build.fingerprint`
3. Output of `sh tools/verify_device.sh`
4. `su -c "dmesg | grep -iE 'BUG:|Oops|WARNING:|panic'"`
5. What you expected vs what happened

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 🔗 Related

[COMPATIBILITY.md](COMPATIBILITY.md) · [SECURITY.md](SECURITY.md)
