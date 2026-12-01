# 📲 Installation — earth Kernel

Phone-only procedure. No PC required. **Read [COMPATIBILITY.md](COMPATIBILITY.md)
first** — flashing on an unsupported ROM base is the most common failure.

> ## ✅ Use `earth-stable-29` / `earth-susfs-10` — the installer is fixed
>
> The older `earth-stable-22` / `earth-susfs-5` ZIPs **cannot be flashed**: a
> packaging bug left AnyKernel3's *example* installer settings in place, so they
> abort with `Unable to determine /dev/block/platform/omap/... partition`.
> That abort happens before anything is written, so it is harmless — but useless.
>
> **`earth-stable-29` and `earth-susfs-10` (built 2026-11-27) fix this.** Same
> kernel configuration, correct installer, all settings hard-asserted in CI.
> Download those instead. See [KI-013](KNOWN_ISSUES.md).

---

## 🔧 Only if you already downloaded an old ZIP

**You do not need this for `earth-stable-29` / `earth-susfs-10` — just flash those.**

If you already have an `earth-stable-22` / `earth-susfs-5` ZIP and would rather not
re-download, its kernel image is **fine**; only `anykernel.sh` — a plain text file
— is wrong. This repairs it. **It compiles nothing.**

1. Download the release ZIP from
   [Releases](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases).
2. Run the repair tool (Python 3.6+, standard library only — works on Linux,
   macOS, Windows and Termux):

   ```bash
   python3 tools/repack_anykernel_zip.py Earth-Lineage24-KSUNext.zip
   ```

3. Flash the generated `Earth-Lineage24-KSUNext-FIXED.zip` in recovery.

The tool sets `BLOCK=boot;`, `IS_SLOT_DEVICE=auto;`, the real `kernel.string`,
and replaces the Galaxy Nexus ramdisk patching with `dump_boot; write_boot;`.
It then runs the same hard assertions CI uses, and refuses to write output if
any of them fail. Every other byte — including the kernel image — is copied
through unchanged (verified by SHA-256 per entry). The original ZIP is never
modified.

> This does **not** make the kernel boot-tested. KI-001 still applies.

## 📥 What to download

| # | File | Where |
|---|---|---|
| 1 | **Stable kernel** `Earth-Lineage24-KSUNext.zip` | [earth-stable-29](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-stable-29) |
| 2 | **KernelSU-Next manager** v3.4.2 | [APK](https://github.com/KernelSU-Next/KernelSU-Next/releases/download/v3.4.2/KernelSU_Next_v3.4.2_33355-release.apk) |
| 3 | *(SUSFS only)* experimental ZIP | [earth-susfs-10](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-susfs-10) |
| 4 | *(SUSFS only)* userspace module | [ksu_module_susfs_1.5.2+.zip](https://github.com/sidex15/susfs4ksu-module/releases/download/v1.5.2%2B_R28/ksu_module_susfs_1.5.2%2B.zip) |

**Start with stable.** Only move to the SUSFS build after stable has proven itself.

---

## ✅ Pre-flight (2 minutes, do not skip)

In Termux:
```bash
uname -r                              # must be 4.19.x — if 5.x, STOP
getprop ro.product.device             # must be earth or aether
getprop ro.vendor.build.fingerprint   # confirm Lineage-24.0-based vendor
```

| Check | Required |
|---|---|
| Device | `earth` or `aether` — the ZIP refuses anything else |
| Kernel family | **4.19.x** |
| ROM base | LineageOS 24.0 / AOSP on that base |
| Recovery | TWRP or OrangeFox installed and working |
| Storage | ZIP downloaded and reachable from recovery |

---

## 🛡️ Step 1 — Back up (your undo button)

**Do this before flashing. Without a backup you have no rollback.**

earth is an **A/B device** (`CONFIG_MTK_AB_OTA_UPDATER=y`). The kernel lives in
the `boot` partition of your **active slot** — `boot_a` or `boot_b`. That is the
only partition this ZIP writes. It does **not** flash `dtbo`, `vendor` or `system`,
and your apps and files are untouched.

### Method 1 — Recovery backup (easiest, no PC, no root)

1. Boot into TWRP / OrangeFox.
2. **Backup** → tick **Boot** → swipe to back up.
3. The backup lands in `/sdcard/TWRP/BACKUPS/<serial>/<date>/` as
   `boot.emmc.win` (plus a `.md5`).
4. **Copy that folder off the phone** — to a PC, an SD card, or cloud storage.
   A backup stored only on the phone is useless if the phone will not boot.

> Ticking **DTBO** as well is harmless, but this kernel does not change dtbo, so
> Boot alone is sufficient to undo it.

### Method 2 — Root shell / Termux (`dd`)

Use this if your recovery has no working Backup, or you want a plain image file.
Requires root on the **currently running** system.

```bash
su
# 1. Which slot am I on?  prints _a or _b
getprop ro.boot.slot_suffix

# 2. Find the boot block device (path varies by firmware)
ls -l /dev/block/by-name/boot* 2>/dev/null || \
ls -l /dev/block/bootdevice/by-name/boot* 2>/dev/null

# 3. Dump the ACTIVE slot's boot partition
SLOT=$(getprop ro.boot.slot_suffix)
dd if=/dev/block/by-name/boot$SLOT of=/sdcard/boot-backup$SLOT.img bs=4M

# 4. Confirm it is not empty (expect tens of MB, not 0)
ls -l /sdcard/boot-backup*.img
```

If step 2 showed a different directory, use that path in step 3. **Copy the
`.img` off the phone afterwards.**

To restore it later, from recovery's terminal or a rooted system:

```bash
dd if=/sdcard/boot-backup_a.img of=/dev/block/by-name/boot_a bs=4M
```

Match the slot suffix to the slot you are restoring.

### Method 3 — Keep your ROM ZIP (always works)

Download the **exact ROM build you are running** and keep the ZIP on the device
or a PC. Reflashing it restores its own stock `boot.img`, which undoes any custom
kernel. This is the fallback that works even with no backup at all — but it also
resets the ROM, so prefer Method 1 or 2.

### Before you continue

| Check | Why |
|---|---|
| Backup exists **and is non-zero in size** | An empty file is not a backup |
| A copy is **off the phone** | A bootlooping phone cannot hand you its own backup |
| You can reach recovery: **Power + Volume Up** | Your way back in |
| You can reach fastboot: **Power + Volume Down** | Last-resort path |

---

## 🔧 Step 2 — Flash the kernel

1. Reboot to recovery
2. **Install** → select `Earth-Lineage24-KSUNext.zip`
3. Swipe to flash
4. **Reboot → System**

| Question | Answer |
|---|---|
| Wipe cache / Dalvik? | **Not needed** |
| Wipe Data? | 🔴 **Never** |
| Which partitions are written? | `boot`, and `dtbo` only if present |
| Are `system`/`vendor`/`vbmeta` touched? | ❌ No |

First boot may take longer than usual. Be patient before assuming a bootloop.

---

## 🔓 Step 3 — Install the manager

1. Install the KernelSU-Next manager APK
2. Open it — it must say **Working**

| Manager says | Meaning | Action |
|---|---|---|
| **Working** | Kernel side is active | Continue |
| **Not installed** | The flashed kernel is not running | Restore your Boot backup |

The manager is authenticated by its **APK signing certificate**, so the
`-spoofed` variant works too. Do not install both.

---

## 🧪 Step 4 *(SUSFS build only)* — install the module

1. Manager → **Modules** → **Install from storage**
2. Select `ksu_module_susfs_1.5.2+.zip`
3. Leave the module **enabled**
4. **Reboot** ← mandatory; rules are applied during boot
5. Verify:

```bash
su -c "dmesg | grep -i susfs"
su -c "ls /data/adb/ksu/bin/ | grep -i susfs"
```

**No `dmesg` output = SUSFS is not running.** Usually the stable ZIP was flashed
by mistake, or the module is disabled.

Configure it through the module's **WebUI** in the manager rather than editing
`config.sh`. Full detail: [SUSFS_USAGE_GUIDE.md](SUSFS_USAGE_GUIDE.md).

⚠️ Leave `sus_su`, `avc_log_spoofing` and `emulate_vold_app_data` **off** — they are
unsupported on this kernel ([KNOWN_ISSUES.md](KNOWN_ISSUES.md) KI-004).

---

## 🔍 Step 5 — Verify

```bash
sh tools/verify_device.sh
```

Strictly read-only. Or check individually:

```bash
uname -r                                                  # 4.19.325…
cat /proc/sys/net/ipv4/tcp_congestion_control              # bbr
cat /proc/pressure/memory                                  # PSI present
cat /proc/swaps                                            # zram active
su -c "dmesg | grep 'energy model register'"               # EAS initialised
su -c "dmesg | grep -iE 'BUG:|Oops|panic|WARNING:'"        # faults
```

**Then use the phone normally for a few days.** Confirm WiFi, Bluetooth, camera,
charging, fingerprint, calls, and thermals under load.

---

## ⏪ Rollback

### Kernel problems / bootloop
1. Hold **Power + Volume Up** to enter recovery
2. **Restore** → your **Boot** (+ DTBO) backup
3. Reboot

### SUSFS module causes a bootloop
1. Recovery → file manager (or the recovery's module manager)
2. Delete `/data/adb/modules/susfs4ksu`
3. Reboot

### Apps crash or storage behaves oddly (SUSFS)
Set the aggressive knob back to `0` (`auto_try_umount`, `hide_*`) and reboot.
Change one setting at a time.

---

## ❓ Common questions

| Question | Answer |
|---|---|
| Do I need to reflash the ROM? | No — only `boot` is replaced |
| Will my data be wiped? | No |
| Can I go back to stock kernel? | Yes — restore the Boot backup |
| Do I need Magisk too? | No — KernelSU-Next provides root |
| Can I use both ZIPs at once? | No — one kernel at a time; they are alternatives |
| Does stable include SUSFS? | ❌ No, by design |
| Is a cache wipe needed? | No |

---

## ⚠️ Honest reminder

CI proves the kernel compiles and contains what it claims. **It does not prove it
boots on your device.** Treat the first flash as a test and keep that Boot backup.

---

## 🔗 Related

[COMPATIBILITY.md](COMPATIBILITY.md) · [SUSFS_USAGE_GUIDE.md](SUSFS_USAGE_GUIDE.md) · [KNOWN_ISSUES.md](KNOWN_ISSUES.md) · [PERFORMANCE.md](PERFORMANCE.md)
