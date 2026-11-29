<div align="center">

# 📋 earth Kernel — Changelog

![earth Kernel build pipeline: clone and patch, compile, verify, package, publish](tools/assets/changelog-banner.svg)

[![Stable build](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/workflows/blank.yml/badge.svg)](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/workflows/blank.yml)
![SUSFS](https://img.shields.io/badge/SUSFS-v1.5.5-purple)
![Boot tested](https://img.shields.io/badge/boot--tested-no-red)

</div>

<!--
  The banner above is an animated SVG. It works because GitHub renders an SVG
  *referenced as an image* in "secure animated mode": scripting is disabled but
  declarative SMIL animation still runs. Inline <svg>, script, style and CSS
  keyframes are all stripped from Markdown, so those routes do not work.
  Asset lives under tools/ so that editing it cannot trigger a build (KI-014).
  GitHub's image proxy caches aggressively, so a changed banner may lag.
-->

> ### ⚠️ The honesty rule
>
> **"Expected benefit" is a reasoned expectation, not a measurement.**
> CI proves compilation, configuration and linked symbols. It does **not** prove
> boot, performance or battery life. Nothing here is flashed automatically, and
> **no build has ever been booted on hardware** — [KI-001](KNOWN_ISSUES.md).

---

## ⚡ At a glance

<table>
<tr><th></th><th>🟢 Stable — start here</th><th>🧪 SUSFS experimental</th></tr>
<tr><td><b>Download</b></td>
    <td><a href="https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-stable-29"><b>earth-stable-29</b></a></td>
    <td><a href="https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-susfs-10"><b>earth-susfs-10</b></a></td></tr>
<tr><td>ZIP</td><td><code>Earth-Lineage24-KSUNext.zip</code></td><td><code>Earth-Lineage24-KSUNext-SUSFS-EXPERIMENTAL.zip</code></td></tr>
<tr><td>Size</td><td>17,295,426 B</td><td>17,305,887 B</td></tr>
<tr><td>CI run</td>
    <td><a href="https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/runs/46193514983">#29</a> ✅ 0 annotations</td>
    <td><a href="https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/runs/46193517165">#10</a> ✅ 0 annotations</td></tr>
<tr><td>Requested options</td><td>147</td><td>163</td></tr>
<tr><td>SUSFS</td><td>❌ none</td><td>✅ v1.5.5 + module R28</td></tr>
<tr><td>Release type</td><td>normal</td><td><b>pre-release</b></td></tr>
<tr><td>Workflow</td><td><code>blank.yml</code></td><td><code>susfs.yml</code></td></tr>
<tr><td>Trigger</td><td>auto on <code>main</code></td><td><b>manual only</b></td></tr>
<tr><td>Tag pattern</td><td><code>earth-stable-&lt;n&gt;</code></td><td><code>earth-susfs-&lt;n&gt;</code></td></tr>
</table>

**Flash one, not both** — they write the same boot partition, so the second
replaces the first. Use stable for a few days before trying SUSFS.

| ✅ What CI proved | ❌ What CI cannot prove |
|---|---|
| Kernel compiles to an ARM64 image | That it boots on a phone |
| Every requested `CONFIG` landed (incl. `=n`) | Performance or battery life |
| Required symbols exist in `System.map` | Camera, fingerprint, charging behaviour |
| Installer settings are correct (hard-asserted) | Root hiding actually defeats a given app |

📖 Per-build deep dives: [stable-29](changelog/earth-stable-29.md) ·
[susfs-10](changelog/earth-susfs-10.md)
🗄️ Superseded: [stable-22](changelog/earth-stable-22.md) ·
[susfs-5](changelog/earth-susfs-5.md)

> **Do not flash `earth-stable-22` or `earth-susfs-5`.** Same kernel config, broken
> installer. They abort in recovery before writing anything — harmless, but
> nothing gets installed. See [KI-013](KNOWN_ISSUES.md).

---

## 🧭 Contents

Jump straight to what you need. Entries are grouped by **what they mean for your
phone**, not by date — five entries below were reverted and are kept only as a
record.


**[🟢 Shipped builds](#shipped)**

- [stable-29 + susfs-10 — first flashable ZIPs](#current)
- [stable-22 + susfs-5 — the feature round](#stable-22)
- [stable-20 — docs stop triggering rebuilds](#stable-20)
- [susfs-4 — SUSFS version recorded](#susfs-4)
- [stable-18 + susfs-3 — ZIPs reach Releases](#stable-18)
- [susfs-2 — first working SUSFS build](#susfs-2)
- [stable-15 — NFS and verifier fixes](#stable-15)
- [stable-11 / -12 — artifact action upgrade](#stable-11)

**[🐛 Fixes that shipped](#fixes)**

- [The packaging defect — why no ZIP could be flashed](#packaging-bugfix)

**[↩️ Reverted experiments](#reverted)**

- [The full revert — back to the known-good configuration](#full-revert)
- [LTO / CFI / SCS experimental build dropped](#scope-change)
- [skmsg.c declaration order](#source-fix)
- [Cache key, action runtime, warning counter](#ci-fix)
- [Phases B + C1 + C2 + C3 — hardening and tuning](#phases)

**[📚 Documentation](#docs)**

- [Phase A — the documentation framework](#phase-a)

**[🧱 Foundations](#foundations)**

- [Earlier foundations](#earlier-foundations)


---

## 🏷️ How to read an entry

Every entry opens with a status line, so you can tell at a glance whether it
affects the kernel you are running.

| Status | Meaning |
|---|---|
| **🟢 CURRENT** | In the builds you should download today |
| **🟢 SHIPPED** | A fix that is present in the current builds |
| **🗄️ SUPERSEDED** | Once published, replaced by a newer build |
| **↩️ REVERTED** | Written or built, then removed in full — **in no published ZIP** |
| **↩️ DECISION** | A deliberate change of direction, with the reason |
| **📚 DOCS** | Documentation only, no kernel change |
| **🧱 BASE** | Early groundwork everything else stands on |

Inside entries, these markers classify individual changes:

| Icon | Meaning |
|:---:|---|
| ✨ | **Added** — new capability |
| 🐛 | **Fixed** — a real defect, with root cause |
| 🔧 | **Changed** — build/verification/tooling improvement |
| 📚 | **Docs** — documentation only |
| ❌ | **Disabled / declined** — with the reason |
| 📊 | **Verified** — what was actually proven |

> Release dates are taken from the GitHub release timestamps. Build numbers, not
> dates, are the ordering key — they are unambiguous.


---

<a id="shipped"></a>

# 🟢 Shipped builds

What actually reached a release ZIP. Newest build number first.


<a id="current"></a>

## stable-29 + susfs-10 — first flashable ZIPs

> **🟢 CURRENT** · published 2026-11-28 · the builds to download today

The packaging fixes were built. **These are the first ZIPs from this repository
that can actually be installed.**

| Build | Tag | Run | Result | ZIP |
|---|---|---|---|---|
| Stable | [`earth-stable-29`](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-stable-29) | [#29 · 46193514983](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/runs/46193514983) | ✅ success · 0 annotations | 17,295,426 B |
| SUSFS | [`earth-susfs-10`](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/releases/tag/earth-susfs-10) | [#10 · 46193517165](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/actions/runs/46193517165) | ✅ success · 0 annotations | 17,305,887 B |

**Kernel configuration is unchanged.** Requested options remain **147** (stable)
/ **163** (SUSFS), and `build-config.txt` is exactly the same size as the
superseded builds — **151,427 B** and **152,043 B**. Only the installer changed.

Every step passed in both runs, including *Package AnyKernel3*, whose installer
checks are now **hard failures**: `BLOCK=boot;`, `IS_SLOT_DEVICE=auto;`,
earth/aether device lock, no OMAP path, no example label, no example ramdisk
patching, `dump_boot;` and `write_boot;` present. A wrong installer would have
failed the build instead of publishing.

⚠️ **Still not boot-tested.** Compilation, config verification and symbol checks
do not prove runtime behaviour. KI-001 remains open. Back up your boot partition
and keep your ROM ZIP available before flashing.

Per-build notes: [earth-stable-29.md](changelog/earth-stable-29.md) ·
[earth-susfs-10.md](changelog/earth-susfs-10.md)


<a id="stable-22"></a>

## stable-22 + susfs-5 — the feature round

> **🗄️ SUPERSEDED** · published 2026-11-28 · same kernel config as current, but the installer could not flash (KI-013)

**Both builds.** Source: `2fc7655` · PR [#12](https://github.com/Skyee06-sys/android_kernel_xiaomi_earth/pull/12)
30 new symbols, all validated `=y` before building.

### 🐛 Fixed — BBR was never actually the default

| | |
|---|---|
| **What** | Added `CONFIG_DEFAULT_BBR=y` |
| **Root cause** | `CONFIG_DEFAULT_TCP_CONG` is a **promptless string** derived from the "Default TCP congestion control" Kconfig *choice*. Assigning it in defconfig is silently discarded, so the choice default `DEFAULT_CUBIC` won. |
| **Impact** | Every release before this one ran **cubic** while the docs claimed bbr. |
| **Expected benefit** | BBR's bottleneck-bandwidth/RTT model generally gives lower queueing latency and better throughput on lossy mobile links than loss-based cubic. |
| **Risk** | Low — BBR v1 was already compiled in; only the default selection changes. |
| 📊 **Verified** | kconfiglib: `DEFAULT_BBR=y`, `DEFAULT_CUBIC=n`, `DEFAULT_TCP_CONG="bbr"`. Confirmed again by CI in the final `.config` for **both** builds. |

Check on device: `cat /proc/sys/net/ipv4/tcp_congestion_control` → should say `bbr`.
On `earth-stable-20` or older it will say `cubic` — that is this bug, not your setup.

### ✨ Added — traffic-control classifiers and actions

`NET_CLS`, `NET_CLS_ACT`, `NET_CLS_U32`, `NET_CLS_FLOWER`, `NET_CLS_CGROUP`,
`NET_ACT_POLICE`, `NET_ACT_MIRRED`

- **Why:** Tier A had added qdiscs (CAKE, FQ_CODEL, PIE, CoDel…) but **no
  classifiers or actions**. A qdisc could be attached but not *fed* — `tc` could
  not sort traffic into classes or police it. The feature was half-usable.
- **Expected benefit:** real, usable shaping. CAKE/FQ_CODEL can now actually
  isolate a game's traffic from a background download, which is the mechanism
  that reduces latency spikes under load.
- **Risk:** low. Additive; nothing changes until you add a `tc` rule.

### ✨ Added — transparent proxy and per-app firewall

| Config | Enables |
|---|---|
| `NFT_TPROXY`, `NETFILTER_XT_TARGET_TPROXY`, `NETFILTER_XT_MATCH_SOCKET` | Transparent proxying (Clash, v2ray, SagerNet) without per-app VPN mode |
| `NETFILTER_XT_MATCH_OWNER` | **uid-based per-app firewall** rules (AFWall+ style) |
| `NETFILTER_XT_MATCH_QUOTA`, `NETFILTER_XT_MATCH_TIME` | Data caps and time-based rules |
| `NETFILTER_XT_TARGET_NOTRACK` | Conntrack bypass for throughput |
| `NFT_FIB_IPV4/IPV6/INET`, `NFT_FIB`, `NFT_SOCKET`, `NFT_OSF` | Policy routing lookups, socket matching, OS fingerprinting in nftables |
| `NETFILTER_INGRESS`, `NF_FLOW_TABLE`, `NF_FLOW_TABLE_INET`, `NFT_FLOW_OFFLOAD` | Flow offload fast path |

- **Why:** these are the pieces Android firewall/proxy apps expect. Without
  `MATCH_OWNER` a per-app firewall cannot match by uid at all.
- **Expected benefit:** per-app blocking can stop background apps from using the
  network (battery + latency); TPROXY avoids the extra VPN-layer overhead.
- **Risk:** low. `NFT_COMPAT` is untouched, so Android `netd`'s existing iptables
  rules keep working — this was checked specifically.

> 🔎 **Two dependency traps found during validation.** `NFT_FIB` is *promptless*
> and is selected by `NFT_FIB_IPV4`/`IPV6`; `NFT_FLOW_OFFLOAD` requires
> `NF_FLOW_TABLE`, which itself requires `NETFILTER_INGRESS`. Requesting only the
> leaf symbols left all three at `n`. Caught before building, not after.

### ✨ Added — monitoring, so tuning can be evidence-based

`CPU_FREQ_TIMES`, `TASKSTATS`, `TASK_DELAY_ACCT`, `TASK_XACCT`,
`TASK_IO_ACCOUNTING`, `SCHEDSTATS`

- **Why:** until now, performance and battery claims could not be checked on the
  device. These expose the counters needed to measure instead of guess.
- **Expected benefit:** `time_in_state` shows how long each CPU frequency was
  actually used, so you can see whether the CPU sits high when idle. Per-task
  delay accounting shows which app is actually stalling on I/O.
- **Risk:** very low, small accounting overhead. `SCHEDSTATS` needs
  `DEBUG_KERNEL` + `PROC_FS`, **not** `DEBUG_FS` — so `DEBUG_FS` stays off.

```bash
su -c "cat /sys/devices/system/cpu/cpufreq/policy0/stats/time_in_state"
su -c "head -3 /proc/schedstat"
```

### 🔧 Changed — the verifier can no longer miss string options

- **What:** it matched only `^CONFIG_…=y$` and ignored string/numeric values
  entirely. That is *why* the BBR bug was invisible for so many builds.
- **Now:** requested string/numeric options are compared against the final
  `.config` and a mismatch fails the build.
- 📊 **Negative-tested:** restoring `"cubic"` produces
  `::error title=Config value not applied::CONFIG_DEFAULT_TCP_CONG wanted "bbr" got "cubic"`
  and exit 1.

### ❌ Declined in this round

| Option | Reason |
|---|---|
| `SCHED_AUTOGROUP` | Desktop/TTY-oriented; can lump all Android apps into one group and **hurt** responsiveness |
| `F2FS_CHECK_FS` | Debug consistency checks — runtime overhead, not a user feature |
| `BLK_WBT`, `F2FS_FS_COMPRESSION` | Available, but behaviour-changing → belong in a separate experimental build, never the stable one |
| Game-controller drivers | Verified available (`JOYSTICK_XPAD`, `HID_SONY`…) but not requested |

### 📊 Verified

- 30/30 new symbols `=y`; **0 regressions** across the existing 116
- `susfs.yml`: 144/144 non-KSU options match
- Verifier dry-run exit 0; both YAML files parse
- `DEBUG_FS`, `ZRAM_MEMORY_TRACKING`, `NFS_FS`, `NFSD`, `SCHED_AUTOGROUP`,
  `F2FS_CHECK_FS` confirmed still **off**
- CI: stable **#22** and SUSFS **#5** both success, **0 annotations**


<a id="stable-20"></a>

## stable-20 — docs stop triggering rebuilds

> **🗄️ SUPERSEDED**

### 🔧 Changed — documentation edits no longer rebuild the kernel

- **What:** `paths-ignore: ['**.md', 'tools/**']` on the push trigger.
- **Why:** every doc merge was firing a ~17-minute kernel build **and** publishing
  a redundant release. That is what created the release pile-up.
- **Benefit:** faster iteration, no wasted CI minutes, no confusing duplicate
  downloads.
- 📊 **Verified:** a later doc-only merge produced **no** new run.

### ✨ Added — `tools/verify_device.sh`

- **What:** a strictly **read-only** runtime report for Termux.
- **Why:** CI proves compilation; nothing proved what actually runs on the phone.
- **Covers:** ROM identity, kernel version, KernelSU-Next, **both SUSFS halves**,
  cpufreq/devfreq governors, thermal zones and temps, zram/PSI, TCP CC,
  filesystems, and a `dmesg` BUG/Oops/panic scan.
- **Risk:** none — no sysfs/procfs writes, no setting changes, no flashing.
- 📊 **Verified:** `sh -n`, `dash -n`, `busybox sh -n`, plus an end-to-end smoke
  test (missing nodes degrade to `n/a`, exit 0).


<a id="susfs-4"></a>

## susfs-4 — SUSFS version recorded

> **🗄️ SUPERSEDED**

### ✨ Added — SUSFS version recorded in `REVISIONS.txt`

- **What:** `susfs_version=`, `susfs_remote=`, `susfs_sha=`, `sus_su=disabled`.
- **Why:** the userspace module requires SUSFS **≥1.5.2**, but the version was
  only visible in CI logs — and log/asset downloads are not always reachable.
  Users had no reliable way to check compatibility before installing.
- **Benefit:** compatibility is checkable from a 480-byte text file on the release
  page. Confirms **v1.5.5** vs module requirement 1.5.2+.
- 📊 **Verified:** `REVISIONS.txt` grew 341 B → 480 B on `earth-susfs-4`.

### 📚 Docs — SUSFS usage guide rewritten

- ROM compatibility matrix (the kernel targets **LineageOS 24.0**; stock MIUI and
  cross-device ports are not supported).
- **WebUI** configuration discovered in module R28 (`webroot/index.html`) — no
  more hand-editing `config.sh`.
- Full 21-knob audit read from the **release tag**, because the module's `main`
  branch is stale at v1.4.2-R12.
- **Two more unsupported knobs found** by reading the SUSFS v1.5.5 kernel-4.19
  source: `avc_log_spoofing` and `emulate_vold_app_data` are **absent** there.
  Documented as leave-off, alongside the already-known `sus_su`.


<a id="stable-18"></a>

## stable-18 + susfs-3 — ZIPs reach Releases

> **🗄️ SUPERSEDED**

### ✨ Added — flashable ZIPs published to GitHub Releases

- **Why:** Actions artifacts require a GitHub **sign-in** and expire after 90
  days — unusable as a shareable download link on a phone.
- **What:** `gh release create` from CI, with `permissions: contents: write`.
  SUSFS publishes as `--prerelease`.
- **Benefit:** direct, permanent, no-sign-in downloads; each release also carries
  `REVISIONS.txt` (exact source SHAs) and `build-config.txt` (the real `.config`).


<a id="susfs-2"></a>

## susfs-2 — first working SUSFS build

> **🗄️ SUPERSEDED**

### 🐛 Fixed — SUSFS API name mismatch broke linking

| | |
|---|---|
| **Symptom** | SUSFS build **#1** failed at link: undefined `susfs_try_umount_all` referenced from `fs/namespace.c` |
| **Root cause** | The 4.19 patch calls `susfs_try_umount_all(uid)`, but SUSFS v1.5.5 defines `susfs_try_umount(target_uid)` |
| **Fix** | `reconcile_api()` rewrites the extern and the call site |
| **Prevention** | `check_symbols()` now resolves every SUSFS/KSU symbol locally before CI — **27/27 resolved** |
| 📊 **Verified** | SUSFS **#2** success in 16m35s, 0 annotations |

> Alternatives were evaluated and rejected: `W-Nana` mirror (329 B, invalid) and
> `TheNoxS1d` v1.5.12 (no `_all`, no `vfs_create_mount`). Neither was better.


<a id="stable-15"></a>

## stable-15 — NFS and verifier fixes

> **🗄️ SUPERSEDED**

### 🐛 Fixed — NFS was breaking the build

| | |
|---|---|
| **Symptom** | Build **#13** failed: `fs/nfs/client.c:625` sets `rpc_clnt.cl_softerr` |
| **Root cause** | `include/linux/sunrpc/clnt.h` in this tree has **no such member** — a latent bug, never exposed because NFS is off in the stock defconfig |
| **Decision** | ❌ `NFS_FS` / `NFS_V3` / `NFS_V4` / `NFSD` stay **off** in both builds |
| **Why not fix it** | A correct fix needs a SUNRPC backport — invasive, and out of scope for a stability-first release |

### 🐛 Fixed — verifier was failing on options we never requested

- **Symptom:** build **#14** compiled fine but verification failed.
- **Root cause:** it checked the *whole* defconfig, including stock entries
  Kconfig legitimately drops (`EXFAT_DISCARD`, `CUSTOM_KERNEL_SAR`,
  `MTK_AB_OTA_UPDATER`, `SHADOW_CALL_STACK`, `CFI_CLANG`, `LTO_CLANG`).
- **Fix:** verification is scoped to `/tmp/requested-config.txt` — only what we
  actually ask for.
- 📊 **Verified:** **#15** success, 0 annotations.


<a id="stable-11"></a>

## stable-11 / -12 — artifact action upgrade

> **🗄️ SUPERSEDED**

### 🔧 Changed — `upload-artifact` v4 → v7

- **Why:** v4 runs on Node.js 20, which GitHub deprecated; the run emitted a
  warning on every build.
- **Benefit:** clean runs, **0 annotations**, no deprecation noise hiding real
  problems.


---

<a id="fixes"></a>

# 🐛 Fixes that shipped

Defects found by audit, with the root cause and the proof.


<a id="packaging-bugfix"></a>

## The packaging defect — why no ZIP could be flashed

> **🟢 SHIPPED** in stable-29 / susfs-10 · broken since build #1

🐛 **Critical packaging defect found by static audit.** `earth-stable-22` and
`earth-susfs-5` both abort in recovery. The kernel image is fine; the AnyKernel3
installer wrapped around it was never configured for this device.

| # | Bug | Before | After |
|---|---|---|---|
| 1 | Block partition | `BLOCK=/dev/block/platform/omap/omap_hsmmc.0/by-name/boot;` (Galaxy Nexus example) | **`BLOCK=boot;`** |
| 2 | A/B slot handling | `IS_SLOT_DEVICE=0;` on an A/B device | **`IS_SLOT_DEVICE=auto;`** |
| 3 | Package verification | lowercase `^block=`/`^is_slot_device=` grep, `\|\| true` | uppercase patterns, **hard assertions that fail the build** |
| 4 | Config verifier | `=n` requests never checked | **`=n` asserted** (1 stable / 4 SUSFS) |
| 5 | Recovery label | `ExampleKernel by osm0sis @ xda-developers` | real kernel name per build |
| 7 | Symbol probe | probed `nfs_init_sbi` with NFS disabled | removed |
| 8 | Install section | Galaxy Nexus ramdisk patching ran on every flash | **`dump_boot; write_boot;`** only |

**Why Bug 1 is fatal:** `ak3-core.sh:941` is `case $BLOCK in /dev/*)`. An absolute
path takes that branch, which only tests `$BLOCK$SLOT` and `$BLOCK` — neither
exists on MT6768 — then aborts at `:991`. The MediaTek `by-name` search at
`:972-979` is in the `*)` branch, reachable only for a token like `boot` or `auto`.

**Why Bug 2 matters:** `earth_defconfig:220` sets `CONFIG_MTK_AB_OTA_UPDATER=y`.
With `IS_SLOT_DEVICE=0`, `ak3-core.sh:882` (`case … in 1|auto)`) never runs, so no
`_a`/`_b` suffix is ever applied.

**Why nobody caught it:** AnyKernel3 commit `ad53675d` (2024-05-09, *"renamed user
set variables"*) uppercased `block=`/`is_slot_device=`. The workflow's lowercase
grep then matched nothing, and `|| true` hid it. The OMAP default predates that
rename, so **this has been broken since build #1**.

📊 **Functionally tested, not just syntax-checked:**
* The real `sed` commands applied to the real upstream `anykernel.sh` → `BLOCK=boot;`, `IS_SLOT_DEVICE=auto;`, correct label, earth/aether lock.
* Branch selection re-evaluated: `BLOCK=boot` → **auto-detect branch**; `IS_SLOT_DEVICE=auto` → **slot detection runs**.
* End-to-end package step against a real ZIP → **exit 0**, all assertions pass.
* Negative test with the unfixed installer → **exit 1**, caught at `^BLOCK=boot;`.
* Verifier `=n` branch: correct config → 0; silently re-enabled option → **1** with a `::error`; absent symbol → 0 (absent means off).
* One over-broad assertion was caught by testing and narrowed: `omap_hsmmc` also appears in an example `insert_line`, so the check is now scoped to `^BLOCK=`.

❌ **Bug 6 deliberately NOT changed.** `supported.versions` is implemented
(`update-binary:323-327`) and LineageOS 24.0 is `android-17.0.0_r1`, so `17` would
be the right value. But it reads `/system/build.prop`, and if that is not
reachable in recovery the comparison aborts a **valid** install. Device
compatibility outranks a version guard, so it stays unset. `do.devicecheck` still
locks the ZIP to `earth`/`aether`.

⚠️ **A rebuild is required.** The fix is in the repository; the two published
releases still contain the broken installer. `INSTALLATION.md` now carries a
prominent warning. Nothing was built.

📚 Docs in the same commit: `INSTALLATION.md` (warning), `KNOWN_ISSUES.md`
(**KI-013**, KI-001 cross-reference), `BUILD_GUIDE.md`, `KERNEL_DETAILS.md`,
`changelog/BUILD-LEDGER.md`.


---

<a id="reverted"></a>

# ↩️ Reverted experiments

Kept deliberately. These were built or written, then removed in full. **None of it is in any published ZIP.** The findings outlive the code.


<a id="full-revert"></a>

## The full revert — back to the known-good configuration

> **↩️ DECISION** · this is the entry that undid the four below

❌ **Phases B, C1, C2 and C3 were reverted in full** by project decision. The
builds are back to the exact source state that produced `earth-stable-22` and
`earth-susfs-5`.

### What was removed

| Area | Removed |
|---|---|
| **Phase B** | clang pinning, GCC SHA pinning, ccache + `actions/cache`, `timeout-minutes`, `concurrency`, warning accounting, build-duration metrics, job summaries, artifact-validation step, `SHA256SUMS.txt`, extra `REVISIONS.txt` fields, the extra checkout step |
| **Phase C1** (12) | `UCLAMP_BUCKETS_COUNT=20`, `SLAB_FREELIST_RANDOM`, `SLAB_FREELIST_HARDENED`, `FORTIFY_SOURCE`, `BPF_UNPRIV_DEFAULT_OFF`, `HARDENED_USERCOPY_FALLBACK=n`, `IDLE_PAGE_TRACKING`, `BLK_CGROUP_IOLATENCY`, `PACKET_DIAG`, `INET_UDP_DIAG`, `INET_RAW_DIAG`, `CGROUP_NET_PRIO` |
| **Phase C2** (4) | `TLS`, `BPF_STREAM_PARSER`, `BLK_DEV_THROTTLING`, `NF_CONNTRACK_TIMEOUT` |
| **Phase C3** | `experimental.yml` deleted (LTO / ThinLTO / CFI / SCS) |
| **Scripts** | `scripts/fix_skmsg_order.py` deleted — only needed because C2 enabled `BPF_STREAM_PARSER`. Also removed a stray committed `.pyc`. |

### Verified, not assumed

| Check | Result |
|---|---|
| `blank.yml` vs commit `2fc7655` | **byte-identical** (`diff -q`) |
| `susfs.yml` vs commit `2fc7655` | **byte-identical** (`diff -q`) |
| Requested options | stable **147**, SUSFS **163** — matches `KERNEL_CONFIG.md` |
| Phase B / C leftovers in either workflow | **none** |
| Steps per workflow | 8 (stable) / 9 (SUSFS), as at `2fc7655` |
| `scripts/port_susfs.py`, `tools/verify_device.sh` | unchanged from `2fc7655` |
| Shell syntax of every `run:` block | passes `bash -n` |

### Why

Roughly half of C1/C2 was server/container functionality that nothing on a phone
uses without explicit userspace setup — feature-list padding rather than benefit.
`HARDENED_USERCOPY_FALLBACK=n` also carried real bootloop risk on a vendor tree
that has never been boot-tested. Rather than keep unproven additions, the project
returns to the last configuration known to build cleanly.

### What did NOT change

* Published releases: **`earth-stable-22`** and **`earth-susfs-5`**, untouched.
* All documentation and the full changelog / build-ledger history, including
  every failure post-mortem. Knowledge is kept; code is reverted.
* `SECURITY_YAMA=n` — still held pending KernelSU-Next / root-tool verification.

### Honest status

**No build of B/C1/C2 ever succeeded**, so nothing was lost from any published
ZIP — those options were never in a release. The three real defects found along
the way stay documented: the comma-in-cache-key bug, the `skmsg.c`
use-before-declaration bug in the LineageOS tree, and the earlier BBR silent
default. The `skmsg.c` bug is **latent again** — harmless while
`BPF_STREAM_PARSER=n`, and recorded in `KNOWN_ISSUES.md` for anyone who enables it.

📚 Docs reverted to their pre-B/C state and corrected in the same commit:
`README.md`, `FEATURES.md`, `FEATURES_LEFT.md`, `SECURITY.md`, `PERFORMANCE.md`,
`BUILD_GUIDE.md`, `KERNEL_CONFIG.md`, `KERNEL_DETAILS.md`, `KNOWN_ISSUES.md`,
`CONTRIBUTING.md`, `FINAL_KERNEL_REPORT.md`, `changelog/DISABLED.md`,
`changelog/BUILD-LEDGER.md`. KI-007…KI-011 are **open again**, with no fix scheduled.


<a id="scope-change"></a>

## LTO / CFI / SCS experimental build dropped

> **↩️ REVERTED** · declined by user decision, never built or tested

> ⚠️ **Historical.** Reverted in full on 2026-11-27 — see the *Full revert*
> entry above. Kept because the findings are still valid.

❌ **Removed `.github/workflows/experimental.yml`.** The project is back to
**two builds only**:

| Workflow | Trigger | Output |
|---|---|---|
| `blank.yml` | push to `main` (docs/tools excluded) + manual | `earth-stable-<n>` release |
| `susfs.yml` | **manual only** | `earth-susfs-<n>` **pre-release** |

**Why:** dropped by project decision. Not because it failed — although it never
succeeded either.

📊 **Honest status of LTO / CFI / SHADOW_CALL_STACK:** they are *selectable* on
this tree with clang+lld (`arch/arm64/Kconfig:61,62,63,988`; `asm/scs.h`;
`Makefile:864-877,894-904`), but they were **never built and never tested**. No
experimental run ever reached the LTO link stage:

| Run | Died at |
|:---:|---|
| #1 | `Restore ccache` — comma in the cache key |
| #2 | compiling `net/core/skmsg.c` — the in-tree declaration-order bug |
| #3 | not diagnosed before the workflow was dropped |

So the correct label is **Available-but-disabled — declined**, *not*
"unsupported" and *not* "experimental". Nothing is claimed about whether LTO
would work here. Both remaining builds set these options to `n`.

🔧 **Focus now:** get **stable** and **SUSFS** green. Stable #25 / SUSFS #8 failed
after the `skmsg.c` fix and were **not diagnosed** (their GitHub run records were
deleted). That is the open question the next build answers.

📚 Docs updated in the same commit: `README.md`, `FEATURES.md` (two-column build
matrix), `SECURITY.md`, `BUILD_GUIDE.md` (two-workflow table),
`KERNEL_CONFIG.md` (declined section), `FEATURES_LEFT.md`, `CONTRIBUTING.md`,
`FINAL_KERNEL_REPORT.md`, `changelog/DISABLED.md`, `changelog/BUILD-LEDGER.md`
(discontinued section; deleted run IDs marked †).


<a id="source-fix"></a>

## skmsg.c declaration order

> **↩️ REVERTED** · a real vendor defect, left unpatched while `BPF_STREAM_PARSER=n` (KI-012)

> ⚠️ **Historical.** Reverted in full on 2026-11-27 — see the *Full revert*
> entry above. Kept because the findings are still valid.

🐛 **A real defect in the LineageOS tree, exposed by Phase C2.** Stable
#24,
SUSFS #7 and
experimental #2
all compiled for ~20 minutes, then failed identically on `net/core/skmsg.o`.

| | Before | After |
|---|---|---|
| `sk_psock_from_strp()` definition | **L812** — *after* its callers | **L789** — before them |
| First call | L791 (implicit declaration) | L799 (properly declared) |
| Order vs upstream v5.4 | inverted | **matches upstream** (def L681 < calls L743/L766) |
| Function body | — | **byte-identical**, not one token changed |

**Root cause.** `net/core/skmsg.c` calls `sk_psock_from_strp()` 21 lines before
defining it, with no forward declaration. Clang rejects that outright:
`implicit declaration of function`, then `incompatible integer to pointer
conversion`, then `static declaration … follows non-static declaration`. Plain
`-Wno-error` does not undo clang's *default-error* diagnostics.

**Why it was invisible until now.** The block is inside
`#if IS_ENABLED(CONFIG_BPF_STREAM_PARSER)`, which the stock defconfig leaves
off — the code was **never compiled**. Turning it on in C2 tested it for the
first time. **The config did not create the bug; it revealed one.**

✨ **Added** `scripts/fix_skmsg_order.py` and a dedicated CI step in all three
workflows. It asserts exact anchors, is idempotent, and fails loudly on drift.

📊 **Regression review (asserted by the script):** line multiset, byte length and
brace balance unchanged; definition stays in the same `#if` region; text outside
the region unchanged; with `BPF_STREAM_PARSER=n` the preprocessed output is
**identical**; definition precedes every call afterwards; second run is a no-op;
a tampered body exits 1.

📊 **Whole-class sweep before rebuilding:** every translation unit C1/C2 newly
enables was scanned for use-before-declaration. **Exactly one** real instance
existed — this one. Four apparent hits were checked by hand and are genuine
prototypes or unused files.

⚠️ Experimental #2 **still did not test LTO** — it died in `net/core`, before the
LTO link stage. That question remains open.

📚 Docs in the same commit: `KERNEL_DETAILS.md` (new §4b local-patch registry with
the regression table), `KNOWN_ISSUES.md` (**KI-012**), `BUILD_GUIDE.md` (patch
scripts + manual invocation), `changelog/BUILD-LEDGER.md` (post-mortem 8).


<a id="ci-fix"></a>

## Cache key, action runtime, warning counter

> **↩️ REVERTED** · the cache-key finding is still valid

> ⚠️ **Historical.** Reverted in full on 2026-11-27 — see the *Full revert*
> entry above. Kept because the findings are still valid.

🐛 **All three Phase B/C workflows failed at `Restore ccache` before compiling.**
Stable #23,
SUSFS #6,
experimental #1.

| | Before | After |
|---|---|---|
| Cache key | `ccache-${{ github.workflow }}-…` — the **display name**, which contains commas | `ccache-${{ env.CACHE_SLUG }}-clang…` — fixed slug `stable` / `susfs` / `experimental` |
| Cache action | `actions/cache@v4` (Node 20, deprecated, force-run on Node 24) | `actions/cache@v5` (native Node 24) |
| Warning counter | `$(grep -c … \|\| echo 0)` → `0\n0` on a clean build | `\|\| true` + `${VAR:-0}` |
| Symbol probe | probed `nfs_init_sbi` although NFS is disabled (KI-002) | probes source-verified C1/C2 symbols instead |
| Release notes | omitted the new C1/C2 features | accurate manifest, explicit exclusions, checksum pointer |

**Root cause:** `actions/cache` rejects commas in keys —
`Key Validation Error: … cannot contain commas`. `github.workflow` is the human
title, not the filename, and every title here has a comma in it.

📊 **Verified before re-dispatch:** all 24 `run:` blocks across the three
workflows pass `bash -n`; every embedded Python verifier passes `compile()`;
all three YAML files parse. **No kernel config was touched by this fix**, so the
C1/C2 validation (16/16, zero regressions) still holds unchanged.

⚠️ Experimental run #1 **did not test LTO** — it died in the cache step. Whether
LTO/CFI/SCS build on this 4.19 MediaTek tree is still an open question.

📚 Docs updated in the same commit: `changelog/BUILD-LEDGER.md` (three failed runs
+ post-mortem 7), `KNOWN_ISSUES.md` (KI-007…011 remain open until a build reaches
the compile step), `BUILD_GUIDE.md`.


<a id="phases"></a>

## Phases B + C1 + C2 + C3 — hardening and tuning

> **↩️ REVERTED** · no build of B/C1/C2 ever succeeded

> ⚠️ **Historical.** Reverted in full on 2026-11-27 — see the *Full revert*
> entry above. Kept because the findings are still valid.

**Kernel + CI change.** Stable and SUSFS gain C1/C2; C3 is isolated in a new
manual-only experimental workflow. Source: this commit.

### 🔧 Phase B — build system hardening

| Change | Before | After | Why |
|---|---|---|---|
| **clang pinned** | `apt-get install clang` (drifts) | `CLANG_VERSION='18'`, uses `clang-18`/`ld.lld-18`/`llvm-*-18`, falls back **loudly** if absent | Reproducibility; a silent upstream clang bump could break the build |
| **GCC binutils pinned** | `-b master` on `android.googlesource.com` | LineageOS GitHub mirrors at fixed SHAs `5e030ea` (aarch64) / `111258a` (arm), verified with `test -x` | `master` moves; also removes a host outside the allowlist |
| **ccache** | none | `actions/cache@v4` + `CC="ccache …"`, stats reported | Every build was a full ~17 min compile |
| **Job timeout** | none (6 h default) | `timeout-minutes: 60` | A hung job must not burn 6 hours |
| **Concurrency** | none | `concurrency` group per workflow+ref, `cancel-in-progress` | Superseded pushes wasted runners |
| **Warning accounting** | invisible (`-Wno-error`) | counted, top `[-W…]` categories listed, in job summary | `-Wno-error` is required by this vendor tree, but warnings must not be hidden |
| **Build duration** | not reported | measured and reported | Requested reporting |
| **Artifact validation** | image presence only | `unzip -t` integrity, image present, **device lock asserted**, REVISIONS/config present | A corrupt ZIP must never be published |
| **Checksums** | none | `SHA256SUMS.txt` published as a release asset | Download integrity |
| **Job summary** | none | `$GITHUB_STEP_SUMMARY` tables for metrics + validation | Visible without opening logs |
| **REVISIONS.txt** | sources only | also compiler, requested pin, both toolchain SHAs, build seconds, warning count | Reproducibility evidence |

### ✨ Phase C1 — safe hardening and tuning (12 options)

`UCLAMP_BUCKETS_COUNT` **5 → 20**, `SLAB_FREELIST_RANDOM`, `SLAB_FREELIST_HARDENED`,
`FORTIFY_SOURCE`, `BPF_UNPRIV_DEFAULT_OFF`, **`HARDENED_USERCOPY_FALLBACK` y → n**,
`IDLE_PAGE_TRACKING`, `BLK_CGROUP_IOLATENCY`, `PACKET_DIAG`, `INET_UDP_DIAG`,
`INET_RAW_DIAG`, `CGROUP_NET_PRIO`.

- **Why:** `UCLAMP_BUCKETS_COUNT` sat at the bottom of its 5–20 range
  (`init/Kconfig:726`) while EAS is genuinely active on this device, so clamp
  granularity was needlessly coarse. `HARDENED_USERCOPY` was already on but
  `FALLBACK=y` (`security/Kconfig:174-180`) downgraded violations to `WARN()`,
  so the hardening was not actually strict.
- **Expected benefit:** finer task-placement/boost precision; heap grooming made
  unreliable; overflow detection; smaller unprivileged BPF surface; usable socket
  and I/O-latency introspection. **Not measured.**
- **Risk:** low. `HARDENED_USERCOPY_FALLBACK=n` can turn a latent vendor-driver
  violation into a crash instead of a warning — that is the intent, and it is why
  boot testing matters.

### ✨ Phase C2 — additional subsystems (4 options)

`TLS` (kTLS), `BPF_STREAM_PARSER` (sockmap), `BLK_DEV_THROTTLING`,
`NF_CONNTRACK_TIMEOUT`.

- **Why:** kTLS and sockmap give proxy/redirect paths a faster route; throttling
  complements the C1 I/O-latency controller; custom conntrack timeouts suit
  mobile-data flow churn.
- **Side effects (predicted and observed):** `STREAM_PARSER=y`, `TLS_DEVICE=n`,
  `BLK_DEV_THROTTLING_LOW=n`, `NF_CT_NETLINK_TIMEOUT=n`.

### 🔧 Verifier — now asserts explicitly-disabled options

Requesting `=n` was previously unverified, so Kconfig could silently re-enable a
symbol via `default y` or a `select`. The verifier now checks `=n` requests in the
final `.config` too. Dry run: **159 `=y` + 2 `=n` + 2 string/numeric**, exit 0.

### 🧪 Phase C3 — new isolated experimental workflow *(superseded — later removed)*

> ⚠️ **Historical entry.** This workflow was **removed on 2026-11-27** by project
> decision. See the *Scope change* entry at the top. Kept for the record only.

`.github/workflows/experimental.yml` — **`workflow_dispatch` only, no `push`
trigger**, publishes `earth-experimental-<n>` as a **pre-release**.

Adds `LTO_CLANG`, `THINLTO`, `CFI_CLANG`, `CFI_PERMISSIVE`, `SHADOW_CALL_STACK`
on top of the stable feature set. **SUSFS deliberately excluded** so an LTO failure
cannot be confused with a SUSFS failure. Built with pinned **clang-16**, better
matched to this 4.19 LTO backport than clang-18.

Availability was verified in-tree, not assumed: `arch/arm64/Kconfig:61,62,63,988`,
`arch/arm64/include/asm/scs.h`, `Makefile:864-877` (ThinLTO + llvm-ar/nm wiring),
`Makefile:894-904` (CFI flags incl. permissive recover). Prerequisites confirmed:
`KALLSYMS=y`, `KASAN` unset, `HAVE_C_RECORDMCOUNT=y`, `FTRACE_MCOUNT_RECORD` unset.

`CFI_PERMISSIVE=y` is deliberate: violations WARN rather than panic, so a vendor
driver violation is diagnosable instead of a bootloop.

⚠️ **LTO on a 4.19 MediaTek vendor tree frequently fails.** A failure here is an
expected, recorded outcome — not hidden. These options stay out of stable and
SUSFS until boot **and** runtime testing succeed.

### 📊 Verified before building

- C1+C2: **16/16** options resolve as requested, including the `=n` request
- Aggregate side effects: **5**, all predicted and documented
- **Regression review: ZERO** previously-enabled options lost
- Guards unchanged: `DEBUG_FS=n`, `NFS_FS=n`, `NFSD=n`, `NFT_COMPAT=y`,
  `THERMAL_WRITABLE_TRIPS=y`, `ZRAM_MEMORY_TRACKING=n`, `SCHED_AUTOGROUP=n`,
  `TRANSPARENT_HUGEPAGE=n`, `MODULE_SIG=n`
- **`LTO_CLANG=n` in stable and SUSFS** — experimental isolation confirmed by config
- All three workflow YAML files parse


---

<a id="docs"></a>

# 📚 Documentation

Documentation-only rounds. No kernel change.


<a id="phase-a"></a>

## Phase A — the documentation framework

> **📚 DOCS** · this is the structure you are reading now

**Documentation only. No kernel, config or workflow change. No build triggered.**

### 📚 Added — the missing documentation set

Nine of the twelve required documents did not exist. Created:
`FEATURES.md`, `KERNEL_CONFIG.md`, `SECURITY.md`, `PERFORMANCE.md`,
`COMPATIBILITY.md`, `INSTALLATION.md`, `BUILD_GUIDE.md`, `KNOWN_ISSUES.md`,
`CONTRIBUTING.md`.

- **Why:** documentation was scattered across a report and a changelog, with no
  dedicated security, compatibility, installation or contribution reference. The
  project could not be audited or contributed to reliably.
- **Benefit:** every claim now has a home with a defined status, and the doc-sync
  rule is written down as a merge gate.

### 📚 Added — evidence-based feature manifest

`FEATURES.md` gives every feature an explicit status (**Enabled / Implemented /
Available-but-disabled / Experimental / Planned / Unsupported**) and a
**source-code citation**.

Notable verified findings recorded there:
- **EAS is genuinely active**, not merely compiled: `kernel/sched/fair.c:7553`
  `find_energy_efficient_cpu()` gated at `:7702`, with the energy model registered
  by MTK's own driver at
  `drivers/misc/mediatek/base/power/cpufreq_v1/src/v2/mtk_cpufreq_main.c:1302`.
  Asymmetric capacities confirmed in `mt6768.dts` (A75 1024 / A55 495).
- **`UCLAMP_BUCKETS_COUNT` is 5**, at the bottom of its permitted **5–20** range
  (`init/Kconfig:726`).

### 📚 Added — generated before/after config manifest

`KERNEL_CONFIG.md` compares all **147** requested options: stock defconfig value
→ built value. **142** differ; **5** were already stock.

### 🐛 Fixed — three documentation inaccuracies

| Claim | Correction | Evidence |
|---|---|---|
| "LTO_CLANG / CFI / SHADOW_CALL_STACK are dropped by Kconfig" | **Available**, not absent. They resolved `n` only because the probe used gcc; arm64 selects `ARCH_SUPPORTS_LTO_CLANG` (`arch/arm64/Kconfig:61`) and `ARCH_SUPPORTS_SHADOW_CALL_STACK` (`:63`), and `asm/scs.h` exists | CI uses clang+lld, so they are genuinely selectable |
| "F2FS_STAT_FS / XATTR / SECURITY could be added" | **Already stock `=y`** — no change was needed | resolved config |
| Group 4 "added SCHEDSTATS" | **Already stock** (`earth_defconfig:378`) — the request was a redundant assertion, not a new feature | stock defconfig |

### 📚 Rewritten — stale documents

- `KERNEL_DETAILS.md` referenced commit `13e8442` and the artifact-only,
  pre-SUSFS workflow. Rewritten against current releases; the verified manager
  signing-certificate details and the environment note are **preserved**.
- `FEATURES_LEFT.md` still presented completed Tier A work as pending. Converted
  into a phase roadmap, with the original audit findings preserved as a
  historical record and marked complete.

### 📊 Verified

- 9 new documents + 2 rewrites; README index and this changelog updated in the
  same commit
- All relative links resolve; no malformed tables
- Doc-only change → `paths-ignore` covers `**.md`, so **no rebuild** was triggered


---

<a id="foundations"></a>

# 🧱 Foundations

The earliest fixes that made the kernel link and boot-build at all.


<a id="earlier-foundations"></a>

## Earlier foundations

> **🧱 BASE** · everything above stands on these

### 🐛 Fixed — `path_umount` undefined (kernel would not link)

- **Root cause:** KernelSU-Next's `feature/kernel_umount.c` calls `path_umount()`
  when `KSU_HAS_PATH_UMOUNT` is set, but that function is a **5.9** API and does
  not exist in 4.19.
- **Fix:** backported the upstream 5.9 implementation into `fs/namespace.c`.
- **Why it matters:** without it there is **no kernel image at all**.

### 🐛 Fixed — WireGuard built twice (duplicate symbols)

- **Symptom:** five consecutive failed builds.
- **Root cause:** earth already ships **WireGuard v1.0.0 in-tree** at
  `drivers/net/wireguard`. Adding `wireguard-linux-compat` produced duplicate
  `wg_*` symbols.
- **Fix:** removed the compat step; just enable `CONFIG_WIREGUARD=y`.
- **Lesson recorded:** never re-add the compat module to this tree.

### 🐛 Fixed — KernelSU hook mode typo and AnyKernel3 device names

- KSU hook configuration corrected to **manual hooks**
  (`KSU_MANUAL_HOOK=y`, `KSU_KPROBES_HOOK=n`) — kprobes are not viable here.
- AnyKernel3 locked to `device.name1=earth`, `name2=aether` so the ZIP **refuses
  to flash** on the wrong device.

### ✨ Added — Tier A feature set

DDR devfreq governors · thermal governors + writable trips (hardware protection
preserved) · CAKE/FQ_CODEL/PIE/CoDel/NETEM + shaping qdiscs · DCTCP/HSTCP/HYBLA/
NV/CDG · nftables + IPv6 NAT + TEE · SquashFS/XFS/Btrfs/HFS+/UDF/JFS · KERNEL_LZ4.
Each validated `=y` with kconfiglib **before** building.

### ✨ Added — SUSFS port, isolated in its own workflow

- `scripts/port_susfs.py`: idempotent, anchor-asserting port with self-verification.
- Repairs needed because earth carries backports: `fs_context`
  (`vfs_create_mount(fc)`), `vfsmount` KABI reserve(4), `task_struct` KABI
  reserve(8), `task_mmu.c` anchor.
- Restores the `CL_ZYGOTE_COPY_MNT_NS` guard that upstream hunk #8 dropped via fuzz.
- **13 SUSFS options `=y`, 3 `=n`** — `SUS_SU` (no kprobes on non-GKI),
  `SUS_OVERLAYFS` (not on 4.19), `HAS_MAGIC_MOUNT` (KSU-Next legacy).


---

## 📚 More detail

| Document | Contents |
|---|---|
| [changelog/BUILD-LEDGER.md](changelog/BUILD-LEDGER.md) | Every CI run, including failures and root causes |
| [changelog/FEATURES.md](changelog/FEATURES.md) | Feature → why → expected benefit |
| [changelog/DISABLED.md](changelog/DISABLED.md) | Everything declined, with reasons |
| [changelog/TEMPLATE.md](changelog/TEMPLATE.md) | How to write the next entry |
| [FINAL_KERNEL_REPORT.md](FINAL_KERNEL_REPORT.md) | Full 9-step audit and rationale |
| [SUSFS_USAGE_GUIDE.md](SUSFS_USAGE_GUIDE.md) | Installing and configuring SUSFS |

---

<div align="center">

🐧 **Stability over feature count.** Every entry above explains *why*, and every
"expected benefit" is labelled as an expectation — not a benchmark. 🐧

</div>
