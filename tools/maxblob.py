"""Max's JSON binary-blob encoding ("data": [size, "png", "<text>"]): 3 bytes -> 4 chars, 6 bits each, LOW bits first."""
import zlib, struct
ALPHA = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"
IDX = {c: i for i, c in enumerate(ALPHA)}
def decode(text, size):
    out = bytearray()
    for i in range(0, len(text), 4):
        v = 0
        for j, ch in enumerate(text[i:i + 4]): v |= IDX[ch] << (6 * j)
        out += bytes((v & 255, (v >> 8) & 255, (v >> 16) & 255))
    return bytes(out[:size])
def encode(data):
    out = []
    for i in range(0, len(data), 3):
        chunk = data[i:i + 3]; v = int.from_bytes(chunk + b'\0' * (3 - len(chunk)), 'little')
        out.append(''.join(ALPHA[(v >> (6 * j)) & 63] for j in range(4)))
    return ''.join(out)[:-(-len(data) * 4 // 3)]   # Max drops the padding characters
def png_ok(b):
    if b[:8] != b'\x89PNG\r\n\x1a\n': return 'bad signature'
    p, n = 8, 0
    while p < len(b):
        ln, typ = struct.unpack('>I4s', b[p:p + 8]); body = b[p + 8:p + 8 + ln]; crc = struct.unpack('>I', b[p + 8 + ln:p + 12 + ln])[0]
        if zlib.crc32(typ + body) & 0xffffffff != crc: return f'bad CRC in {typ}'
        p += 12 + ln; n += 1
        if typ == b'IEND': return f'ok: {n} chunks, ends exactly at {p} of {len(b)}'
    return 'no IEND'
