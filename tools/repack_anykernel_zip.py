#!/usr/bin/env python3
"""
Repair the installer inside an already-built earth AnyKernel3 ZIP.

WHY THIS EXISTS
---------------
Releases earth-stable-22 and earth-susfs-5 shipped AnyKernel3's Galaxy Nexus
*example* installer settings. They abort in recovery with:

    Unable to determine /dev/block/platform/omap/omap_hsmmc.0/by-name/boot
    partition. Aborting...

The kernel image inside those ZIPs is fine. Only `anykernel.sh` -- a plain text
file -- is wrong. This script rewrites that one file and repackages the ZIP.

THIS DOES NOT COMPILE ANYTHING. No toolchain, no CI, no kernel build. The
kernel image, ramdisk tools and every other byte are copied through untouched.

USAGE
-----
    python3 repack_anykernel_zip.py Earth-Lineage24-KSUNext.zip
    python3 repack_anykernel_zip.py in.zip out.zip

Requires only Python 3.6+ (standard library). Works on Linux, macOS, Windows
and Termux.

WHAT IT CHANGES
---------------
    BLOCK=boot;                 was an OMAP absolute path -> abort
    IS_SLOT_DEVICE=auto;        was 0, but earth is an A/B device
    kernel.string=<real name>   was "ExampleKernel by osm0sis"
    install section             was Galaxy Nexus ramdisk patching; now
                                dump_boot; write_boot;

Every change is asserted afterwards. If any assertion fails the script exits
non-zero and writes no output file.

SAFETY
------
The original ZIP is never modified. Output goes to a new file. Keep your stock
boot image or ROM ZIP available before flashing any custom kernel: these
kernels have never been boot-tested on hardware (see KNOWN_ISSUES.md KI-001).
"""

import os
import re
import shutil
import sys
import zipfile

STABLE_LABEL = "earth Kernel 4.19.325 (LineageOS 24.0 + KernelSU-Next)"
SUSFS_LABEL = "earth Kernel 4.19.325 SUSFS v1.5.5 EXPERIMENTAL (LineageOS 24.0)"

INSTALL_SECTION = (
    "# boot install\n"
    "# Kernel-only install for earth (MT6768). ak3-core.sh auto-detects\n"
    "# Image.gz-dtb, so no ramdisk patching is needed or wanted.\n"
    "dump_boot;\n"
    "write_boot;\n"
    "## end boot install\n"
)

# Ramdisk-patching helpers that must not survive in a kernel-only install.
BANNED_CALL = re.compile(
    r"^\s*(backup_file|insert_line|append_file|patch_fstab|replace_string"
    r"|replace_section|replace_file|restore_file)\s",
    re.M,
)


def die(msg):
    sys.stderr.write("ERROR: %s\n" % msg)
    sys.exit(1)


def fix_anykernel(text, label):
    """Apply the installer fixes to anykernel.sh contents."""
    out = text

    # Bug 1: BLOCK must be a partition *token*, not an absolute path.
    # ak3-core.sh:941 `case $BLOCK in /dev/*)` takes a dead-end branch for
    # absolute paths; the MediaTek by-name search only runs for tokens.
    if re.search(r"^BLOCK=", out, re.M):
        out = re.sub(r"^BLOCK=.*$", "BLOCK=boot;", out, count=1, flags=re.M)
    else:
        die("no BLOCK= line found -- not an AnyKernel3 installer?")

    # Bug 2: earth is A/B (earth_defconfig CONFIG_MTK_AB_OTA_UPDATER=y).
    if re.search(r"^IS_SLOT_DEVICE=", out, re.M):
        out = re.sub(
            r"^IS_SLOT_DEVICE=.*$", "IS_SLOT_DEVICE=auto;", out, count=1, flags=re.M
        )
    else:
        die("no IS_SLOT_DEVICE= line found")

    # Bug 5: show the real kernel name in recovery.
    if re.search(r"^kernel.string=", out, re.M):
        out = re.sub(
            r"^kernel.string=.*$", "kernel.string=" + label, out, count=1, flags=re.M
        )

    # Bug 8: drop the Galaxy Nexus example ramdisk patching entirely.
    begin = out.find("# boot install")
    end = out.find("## end boot install")
    if begin == -1 or end == -1 or end < begin:
        die("could not locate the '# boot install' ... '## end boot install' block")
    out = out[:begin] + INSTALL_SECTION + out[end + len("## end boot install\n") :]

    return out


def verify(text):
    """Same hard assertions CI runs. Returns a list of problems."""
    problems = []
    for pat in (
        r"^BLOCK=boot;",
        r"^IS_SLOT_DEVICE=auto;",
        r"^device\.name1=earth",
        r"^device\.name2=aether",
        r"^dump_boot;",
        r"^write_boot;",
    ):
        if not re.search(pat, text, re.M):
            problems.append("missing required line matching %s" % pat)

    if re.search(r"^BLOCK=.*omap_hsmmc", text, re.M):
        problems.append("BLOCK still points at the OMAP example path")
    if re.search(r"^kernel\.string=ExampleKernel", text, re.M):
        problems.append("kernel.string is still the AnyKernel3 example label")
    m = BANNED_CALL.search(text)
    if m:
        problems.append("example ramdisk patching still present: %s" % m.group(1))
    return problems


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.stderr.write(__doc__)
        return 2

    src = sys.argv[1]
    if not os.path.isfile(src):
        die("no such file: %s" % src)

    if len(sys.argv) >= 3:
        dst = sys.argv[2]
    else:
        base, ext = os.path.splitext(src)
        dst = base + "-FIXED" + (ext or ".zip")

    if os.path.abspath(src) == os.path.abspath(dst):
        die("output path must differ from the input ZIP")

    if not zipfile.is_zipfile(src):
        die("not a ZIP file: %s" % src)

    with zipfile.ZipFile(src) as zin:
        names = zin.namelist()

        if "anykernel.sh" not in names:
            die(
                "anykernel.sh is not at the ZIP root. This is not an AnyKernel3 "
                "ZIP (or it was repacked into a subfolder)."
            )

        # The kernel image must already be present -- we never build one.
        images = [
            n
            for n in names
            if os.path.basename(n) in ("Image.gz-dtb", "Image.gz", "Image", "Image.lz4")
        ]
        if not images:
            die("no kernel image (Image.gz-dtb / Image.gz / Image) inside the ZIP")

        original = zin.read("anykernel.sh").decode("utf-8")

        is_susfs = any("SUSFS" in os.path.basename(n).upper() for n in images) or (
            "susfs" in os.path.basename(src).lower()
        )
        label = SUSFS_LABEL if is_susfs else STABLE_LABEL

        fixed = fix_anykernel(original, label)
        problems = verify(fixed)
        if problems:
            for p in problems:
                sys.stderr.write("  - %s\n" % p)
            die("verification failed; no output written")

        # Copy every entry through, preserving compression and permissions.
        tmp = dst + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                data = fixed.encode("utf-8") if info.filename == "anykernel.sh" else zin.read(info.filename)
                new = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                new.compress_type = info.compress_type
                new.external_attr = info.external_attr
                new.internal_attr = info.internal_attr
                new.create_system = info.create_system
                new.comment = info.comment
                zout.writestr(new, data)

    # Re-read the written ZIP and verify what actually landed on disk.
    with zipfile.ZipFile(tmp) as zcheck:
        bad = zcheck.testzip()
        if bad:
            os.remove(tmp)
            die("output ZIP is corrupt at %s" % bad)
        landed = zcheck.read("anykernel.sh").decode("utf-8")
        problems = verify(landed)
        if problems:
            os.remove(tmp)
            for p in problems:
                sys.stderr.write("  - %s\n" % p)
            die("post-write verification failed; no output written")
        if len(zcheck.namelist()) != len(names):
            os.remove(tmp)
            die("entry count changed during repack")

    shutil.move(tmp, dst)

    print("Repacked: %s" % dst)
    print("  kernel image : %s (untouched)" % ", ".join(images))
    print("  entries      : %d (all preserved)" % len(names))
    print("  installer    :")
    for line in landed.splitlines():
        if re.match(r"^(BLOCK|IS_SLOT_DEVICE|kernel\.string|device\.name[12])=", line):
            print("    " + line)
    print("    dump_boot; write_boot;   (kernel-only, no ramdisk patching)")
    print("")
    print("Verified. Flash %s in recovery." % os.path.basename(dst))
    print("Keep your stock boot image / ROM ZIP handy: KI-001, never boot-tested.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
