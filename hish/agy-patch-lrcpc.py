# Rewrite LDAPR{,B,H} (FEAT_LRCPC) to LDAR{,B,H} (Armv8.0, stronger ordering) in executable segments.
import struct, sys
src, dst = sys.argv[1], sys.argv[2]
b = bytearray(open(src, 'rb').read())
assert b[:4] == b'\x7fELF' and b[4] == 2
phoff, = struct.unpack_from('<Q', b, 0x20); phentsize, phnum = struct.unpack_from('<HH', b, 0x36)
n = lrcpc2 = 0
for i in range(phnum):
    p_type, p_flags, p_off, _, _, p_filesz = struct.unpack_from('<IIQQQQ', b, phoff + i*phentsize)
    if p_type != 1 or not p_flags & 1: continue
    for o in range(p_off, p_off + p_filesz - 3, 4):
        w, = struct.unpack_from('<I', b, o)
        if w & 0x3FFFFC00 == 0x38BFC000:
            size, rn, rt = w >> 30, (w >> 5) & 31, w & 31
            struct.pack_into('<I', b, o, (size << 30) | 0x08DFFC00 | (rn << 5) | rt); n += 1
        elif w & 0x3F200C00 == 0x19000000:
            lrcpc2 += 1
print(f'ldapr patched={n} ldapur-like(lrcpc2, not patched)={lrcpc2}')
if dst != '-': open(dst, 'wb').write(b)
