#!/usr/bin/env python3
"""
mkbootimg.py - minimal pure-Python Android boot image (header v2) packer.

Why: `mkbootimg` is not on PyPI and AOSP only ships sources; for the MT6771
"UEFI as boot.img" trick we only need header v2 with fixed offsets. This is a
self-contained implementation (no external tools).

Matches the parameters used by linux-mediatek/edk2-mtk (T1100 / MT6771):
  base 0x40000000, kernel_offset 0x80000, dtb_offset 0x14000000,
  tags_offset 0x14000000, ramdisk_offset 0x15000000, pagesize 2048

Usage:
  python tools/mkbootimg.py --kernel uefi.fd.gz --dtb pbbm00.dtb \
      --ramdisk ramdisk --output boot-PBBM00.img
  python tools/mkbootimg.py --print-header boot-PBBM00.img
"""
import argparse
import hashlib
import os
import struct
import sys

MAGIC = b"ANDROID!"
NAME_SIZE = 16
ARGS_SIZE = 512
EXTRA_ARGS_SIZE = 1024
V1_HEADER_SIZE = 1648
V2_HEADER_SIZE = 1660  # 8 + 10*4 + 16 + 512 + 8*4 + 1024 + 4 + 8 + 4 + 4 + 8


def pad(data, page):
    if page <= 0:
        return data
    return data + b"\x00" * ((page - len(data) % page) % page)


def encode_os_field(ver="11.0.0", patch="2022-07"):
    major, minor, patchl = [int(x) for x in ver.split(".")]
    y, m = [int(x) for x in patch.split("-")]
    v = (major << 14) | (minor << 7) | patchl
    p = ((y - 2000) << 4) | m
    return (v << 11) | p


def build(kernel, ramdisk, second, dtb, page, base, kernel_offset, ramdisk_offset,
          second_offset, tags_offset, dtb_offset, cmdline, name, os_field,
          header_version=2, append_dtb=False):
    if append_dtb and dtb:
        # 与 A7x 原厂 boot.img 一致：dtb 直接追加在 kernel 后面，头部 dtb 段为 0
        kernel = kernel + dtb
        dtb = b""
    sha = hashlib.sha1()
    sha.update(kernel)
    sha.update(ramdisk)
    sha.update(second)
    sha.update(dtb)
    id_bytes = sha.digest() + b"\x00" * 12  # 32-byte id[8]
    id_words = list(struct.unpack("<8I", id_bytes))

    common = (
        MAGIC,
        len(kernel), base + kernel_offset,
        len(ramdisk), base + ramdisk_offset,
        len(second), base + second_offset,
        base + tags_offset,
        page,
        header_version,
        os_field,
        name.encode()[:NAME_SIZE].ljust(NAME_SIZE, b"\x00"),
        cmdline.encode()[:ARGS_SIZE].ljust(ARGS_SIZE, b"\x00"),
        *id_words,
        b"\x00" * EXTRA_ARGS_SIZE,
        0,                      # recovery_dtbo_size
        0,                      # recovery_dtbo_offset
    )
    if header_version == 1:
        header = struct.pack("<8s10I16s512s8I1024sIqI", *common, V1_HEADER_SIZE)
        want = V1_HEADER_SIZE
    else:
        header = struct.pack("<8s10I16s512s8I1024sIqIIQ", *common, V2_HEADER_SIZE,
                             len(dtb), base + dtb_offset if dtb else 0)
        want = V2_HEADER_SIZE
    if len(header) != want:
        raise SystemExit("internal error: header size %d != %d" % (len(header), want))

    out = bytearray()
    out += pad(header, page)
    out += pad(kernel, page)
    out += pad(ramdisk, page)
    if second:
        out += pad(second, page)
    if dtb:
        out += pad(dtb, page)
    return bytes(out)


def print_header(path):
    data = open(path, "rb").read(2048)
    (magic, ksize, kaddr, rsize, raddr, ssize, saddr, tags, page, hver, osf,
     name, cmdline) = struct.unpack_from("<8s10I16s512s", data, 0)
    if hver == 1:
        _rdtbo_size, _rdtbo_off, hsize = struct.unpack_from("<IQI", data, 1632)
        dsize, daddr = 0, 0
    else:
        _rdtbo_size, _rdtbo_off, hsize, dsize, daddr = struct.unpack_from("<IQIIQ", data, 1632)
    ver, patch = osf >> 11, osf & 0x7FF
    print("magic      :", magic)
    print("kernel     : %d bytes @ %#x" % (ksize, kaddr))
    print("ramdisk    : %d bytes @ %#x" % (rsize, raddr))
    print("second     : %d bytes @ %#x" % (ssize, saddr))
    print("tags       : %#x" % tags)
    print("page_size  :", page)
    print("header_ver :", hver)
    print("header_size:", hsize)
    print("os         : %d.%d.%d  patch %d-%02d" % (ver >> 14, (ver >> 7) & 0x3F, ver & 0x7F,
                                                 2000 + (patch >> 4), patch & 0xF))
    print("dtb        : %d bytes @ %#x" % (dsize, daddr))
    print("name       :", name.rstrip(b"\x00").decode(errors="replace"))
    print("cmdline    :", cmdline.rstrip(b"\x00").decode(errors="replace"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kernel", default="")
    ap.add_argument("--ramdisk", default="")
    ap.add_argument("--second", default="")
    ap.add_argument("--dtb", default="")
    ap.add_argument("--append-dtb", action="store_true",
                    help="append dtb after kernel instead of a separate dtb section (stock A7x layout)")
    ap.add_argument("--output", default="boot.img")
    ap.add_argument("--header_version", type=int, default=2)
    ap.add_argument("--pagesize", type=int, default=2048)
    ap.add_argument("--base", type=lambda x: int(x, 0), default=0x40000000)
    ap.add_argument("--kernel_offset", type=lambda x: int(x, 0), default=0x80000)
    ap.add_argument("--ramdisk_offset", type=lambda x: int(x, 0), default=0x15000000)
    ap.add_argument("--second_offset", type=lambda x: int(x, 0), default=0)
    ap.add_argument("--tags_offset", type=lambda x: int(x, 0), default=0x14000000)
    ap.add_argument("--dtb_offset", type=lambda x: int(x, 0), default=0x14000000)
    ap.add_argument("--cmdline", default="bootopt=64S3,32N2,64N2")
    ap.add_argument("--name", default="")
    ap.add_argument("--os_version", default="11.0.0")
    ap.add_argument("--os_patch_level", default="2022-07")
    ap.add_argument("--print-header", default="")
    a = ap.parse_args()

    if a.print_header:
        print_header(a.print_header)
        return 0

    if a.header_version not in (1, 2):
        sys.exit("header_version must be 1 or 2")
    if not a.kernel or not os.path.exists(a.kernel):
        sys.exit("missing or invalid --kernel")

    def read(p, what):
        if not p:
            return b""
        if not os.path.exists(p):
            raise SystemExit("missing --%s file: %s" % (what, p))
        return open(p, "rb").read()

    os_field = encode_os_field(a.os_version, a.os_patch_level)
    img = build(read(a.kernel, "kernel"), read(a.ramdisk, "ramdisk"),
                read(a.second, "second"), read(a.dtb, "dtb"),
                a.pagesize, a.base, a.kernel_offset, a.ramdisk_offset,
                a.second_offset, a.tags_offset, a.dtb_offset,
                a.cmdline, a.name, os_field,
                a.header_version, a.append_dtb)
    with open(a.output, "wb") as f:
        f.write(img)
    print("[+] wrote %s (%d bytes, %d pages of %d)" % (a.output, len(img), len(img) // a.pagesize, a.pagesize))
    return 0


if __name__ == "__main__":
    sys.exit(main())
