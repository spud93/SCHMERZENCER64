"""Unpack / pack a frozen Max for Live .amxd (ampf container with mx@c payload)."""
import struct, sys

def _u32(b, o): return struct.unpack('>I', b[o:o+4])[0]

def unpack(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'ampf' and d[24:28] == b'ptch', 'not an amxd'
    pre = d[:24]                      # ampf/meta header, kept verbatim
    plen = struct.unpack('<I', d[28:32])[0]  # outer wrapper is little-endian
    payload = d[32:32 + plen]
    assert len(payload) == plen and len(d) == 32 + plen, 'trailing bytes'
    assert payload[:4] == b'mx@c'
    hdr = payload[:16]
    dlst_off = _u32(payload, 12)
    assert payload[dlst_off:dlst_off+4] == b'dlst'
    dlst_len = _u32(payload, dlst_off + 4)
    assert dlst_off + dlst_len == plen
    files, o = [], dlst_off + 8
    while o < dlst_off + dlst_len:
        assert payload[o:o+4] == b'dire'
        n = _u32(payload, o + 4); end = o + n; p = o + 8; e = {}
        while p < end:
            tag = payload[p:p+4]; ln = _u32(payload, p + 4)
            e[tag] = payload[p+8:p+ln]; p += ln
        sz = _u32(e[b'sz32'], 0); of = _u32(e[b'of32'], 0)
        files.append(dict(type=e[b'type'], fnam=e[b'fnam'], vers=e[b'vers'],
                          flag=e[b'flag'], mdat=e[b'mdat'], data=payload[of:of+sz]))
        o = end
    return dict(pre=pre, hdr=hdr, files=files)

def _chunk(tag, body): return tag + struct.pack('>I', len(body) + 8) + body

def pack(dev):
    off, body, dire = 16, b'', b''
    for f in dev['files']:
        body += f['data']
        e = (_chunk(b'type', f['type']) + _chunk(b'fnam', f['fnam']) +
             _chunk(b'sz32', struct.pack('>I', len(f['data']))) +
             _chunk(b'of32', struct.pack('>I', off)) +
             _chunk(b'vers', f['vers']) + _chunk(b'flag', f['flag']) +
             _chunk(b'mdat', f['mdat']))
        dire += _chunk(b'dire', e); off += len(f['data'])
    dlst = _chunk(b'dlst', dire)
    payload = dev['hdr'][:12] + struct.pack('>I', 16 + len(body)) + body + dlst
    return dev['pre'] + b'ptch' + struct.pack('<I', len(payload)) + payload

if __name__ == '__main__':
    src = sys.argv[1]
    dev = unpack(src)
    for f in dev['files']:
        print(f['fnam'].rstrip(b'\0'), len(f['data']), f['data'][-4:])
    ok = pack(dev) == open(src, 'rb').read()
    print('byte-identical repack:', ok)
    sys.exit(0 if ok else 1)
