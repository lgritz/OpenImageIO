#!/usr/bin/env python3

# Copyright Contributors to the OpenImageIO project.
# SPDX-License-Identifier: Apache-2.0
# https://github.com/AcademySoftwareFoundation/OpenImageIO

"""Generator for the bomb-precincts.j2c and bomb-blocks.j2c fixtures in this
directory. The files are committed, so this only needs to be run if they must
be regenerated:

    python3 make_malformed_j2k.py .

They are plain JPEG 2000 (not HTJ2K) codestreams, with complete headers but
almost no data, so they exercise the OpenJPEG side of the reader.
"""

import struct
import sys


def codestream(width, height, levels, xcb, ycb, precincts=b'', ncomps=3):
    """One 8-bit tile. xcb and ycb are log2 of the codeblock size; precincts
    holds one (log2 height << 4 | log2 width) byte per resolution."""
    siz = struct.pack('>HHHIIIIIIIIH', 0xFF51, 38 + 3 * ncomps, 0, width,
                      height, 0, 0, width, height, 0, 0, ncomps)
    siz += bytes([7, 1, 1]) * ncomps
    cod = struct.pack('>HHBBHBBBBBB', 0xFF52, 12 + len(precincts),
                      1 if precincts else 0, 0, 1, 0, levels, xcb - 2,
                      ycb - 2, 0, 1) + precincts
    nbands = 3 * levels + 1
    qcd = struct.pack('>HHB', 0xFF5C, 3 + nbands, 0x40) + b'\x40' * nbands
    data = bytes(16)
    sot = struct.pack('>HHHIBB', 0xFF90, 10, 0, 14 + len(data), 0, 1)
    return (b'\xff\x4f' + siz + cod + qcd + sot + b'\xff\x93' + data
            + b'\xff\xd9')


def main(outdir):
    def write(name, data):
        with open(outdir + '/' + name, 'wb') as f:
            f.write(data)
        print('wrote %s (%d bytes)' % (name, len(data)))

    # 2x2 precincts: over 2 million packets, for which OpenJPEG allocates GBs
    # of bookkeeping to decode 6 MB of pixels.
    write('bomb-precincts.j2c',
          codestream(1024, 2048, 5, 6, 6, b'\x11' * 6))

    # The default precincts, so a valid file could be this small, but 4x4
    # codeblocks, for each of which OpenJPEG allocates about 400 bytes.
    write('bomb-blocks.j2c', codestream(4096, 4096, 5, 2, 2))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
