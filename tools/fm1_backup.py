#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""A complete backup of an FM-1 running Felucca / RudimentSeq, from the terminal (web/fm1backup.js captureBackup, ported).

    python3 tools/fm1_backup.py FILE.json [--port NAME]

Writes the same "felucca-backup" JSON the web installer saves (restore it from that page: Return to official
firmware, or the editor). Reads only: the current music, saved music, sound banks, samples and settings, each
checked against the CRC-32 the FM-1 reports. Stop playback first. Needs mido with python-rtmidi (as fm1_install.py).
Exit codes: 0 done, 1 failed, 3 FM-1 not found.
"""
import argparse
import base64
import datetime
import json
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fm1_install as I  # noqa: E402

HDR = [0x7D, 0x46, 0x4C]                      # 7D 'F' 'L'
INFO, LIST, GET = 1, 65, 66
CHUNK = 256
IDS_ALL = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 32, 33, 34]
IDS_V2 = [i for i in IDS_ALL if i != 9]
IDS_V1 = [i for i in IDS_V2 if i != 8]
ERR = {1: "invalid archive object", 2: "archive data failed validation", 3: "stop playback first",
       4: "flash write failed", 5: "start a fresh backup"}


def u32(a, off=0):
    if len(a) < off + 5 or a[off + 4] > 15:
        raise RuntimeError("invalid archive number")
    return a[off] | a[off + 1] << 7 | a[off + 2] << 14 | a[off + 3] << 21 | a[off + 4] << 28


def enc32(n):
    return [(n >> (i * 7)) & (15 if i == 4 else 127) for i in range(5)]


def unpack(a, size):
    out = bytearray(size)
    i = j = 0
    while j < size:
        n = min(7, size - j)
        if i >= len(a):
            raise RuntimeError("short archive chunk")
        mask = a[i]
        i += 1
        if mask >> n:
            raise RuntimeError("invalid archive bytes")
        for k in range(n):
            if i >= len(a) or a[i] > 127:
                raise RuntimeError("short archive chunk")
            out[j] = a[i] | ((mask >> k) & 1) << 7
            i += 1
            j += 1
    if i != len(a):
        raise RuntimeError("trailing archive bytes")
    return bytes(out)


def check(rc):
    if rc:
        raise RuntimeError(ERR.get(rc, f"archive error {rc}"))


class Link:
    def __init__(self, mlink):
        self.l = mlink

    def request(self, cmd, args, timeout=1.2, retries=0):
        for attempt in range(retries + 1):
            self.l.drain()
            if not self.l.send(bytes([0xF0, *HDR, cmd, *args, 0xF7])):
                raise RuntimeError("send failed")
            deadline = I.time.monotonic() + timeout
            while True:
                left = deadline - I.time.monotonic()
                if left <= 0:
                    break
                p = self.l.read(left)
                if p and len(p) >= 6 and list(p[1:4]) == HDR and p[4] == cmd:
                    return list(p[5:-1])
            if attempt == retries:
                raise RuntimeError("backup timed out: keep the FM-1 connected and stopped")


def info_of(a):
    pos = a.index(0)
    version = bytes(a[:pos]).decode("ascii", "replace")
    return version


def manifest_of(a):
    if a[0] != 1:
        raise RuntimeError("unsupported archive protocol")
    check(a[1])
    n = a[2]
    ids = next((x for x in (IDS_ALL, IDS_V2, IDS_V1) if len(x) == n), None)
    if not ids or len(a) != 3 + n * 11:
        raise RuntimeError("incomplete archive manifest")
    out = []
    for i, id_ in enumerate(ids):
        p = 3 + i * 11
        if a[p] != id_:
            raise RuntimeError("unexpected archive object")
        size, crc = u32(a, p + 1), u32(a, p + 6)
        if size > (81920 if id_ >= 32 else 3840) or (not size and crc):
            raise RuntimeError("archive object too large")
        out.append((id_, size, crc))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--port", metavar="NAME")
    a = ap.parse_args(argv)
    be = I.MidoBackend()
    up = I.Updater(be, a.port)
    dev = up.find()
    if not dev:
        print("no FM-1 found", file=sys.stderr)
        return 3
    print(f"FM-1: {dev.id.text} on {dev.name}")
    link = Link(dev.link)
    try:
        version = info_of(link.request(INFO, [], timeout=3))
        print(f"firmware: {version}")
        man = manifest_of(link.request(LIST, [], timeout=3))
        total = sum(s for _, s, _ in man)
        done = 0
        objects = []
        for id_, size, crc in man:
            data = bytearray()
            off = 0
            while off < size:
                n = min(CHUNK, size - off)
                r = link.request(GET, [id_, *enc32(off), n & 127, n >> 7], timeout=1.0, retries=1)
                check(r[1])
                if r[0] != id_ or u32(r, 2) != off or (r[7] | r[8] << 7) != n:
                    raise RuntimeError("unexpected backup reply")
                data += unpack(r[9:], n)
                off += n
                done += n
                print(f"\rreading {done * 100 // max(total, 1):3d}%  (object {id_}, {size} B)", end="", flush=True)
            if zlib.crc32(bytes(data)) & 0xFFFFFFFF != crc:
                raise RuntimeError(f"object {id_} changed during the backup: try again while stopped")
            objects.append({"id": id_, "size": size, "crc": crc, "data": base64.b64encode(bytes(data)).decode()})
        print()
        if not objects[0]["size"] or not objects[1]["size"]:
            raise RuntimeError("the backup is missing the current music or settings")
        out = {"format": "felucca-backup", "version": 1, "firmware": version,
               "created": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
               "objects": objects}
        with open(a.file, "w") as f:
            json.dump(out, f)
        print(f"saved {a.file}: {len(objects)} objects, {total} bytes of music, banks, samples and settings")
        return 0
    except RuntimeError as e:
        print(f"\nfailed: {e}", file=sys.stderr)
        return 1
    finally:
        dev.link.close()


if __name__ == "__main__":
    sys.exit(main())
