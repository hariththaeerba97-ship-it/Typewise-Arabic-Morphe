#!/usr/bin/env python3
"""4-byte align stored APK entries without changing signed entry payloads."""
import argparse, struct
from pathlib import Path
LOCAL=0x04034B50; CENTRAL=0x02014B50; EOCD=0x06054B50; ALIGN=0xD935

def strip(extra):
    out=bytearray(); p=0
    while p+4<=len(extra):
        fid,size=struct.unpack_from('<HH',extra,p); end=p+4+size
        if end>len(extra): break
        if fid!=ALIGN: out.extend(extra[p:end])
        p=end
    out.extend(extra[p:]); return bytes(out)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('input',type=Path); ap.add_argument('output',type=Path); a=ap.parse_args()
    data=a.input.read_bytes(); start=max(0,len(data)-65557); ep=data.rfind(b'PK\x05\x06',start)
    if ep<0: raise ValueError('ZIP EOCD not found')
    eocd=bytearray(data[ep:ep+22]); sig,disk,cddisk,nd,nt,cdsize,cdoff,clen=struct.unpack('<IHHHHIIH',eocd)
    if sig!=EOCD or disk or cddisk or nd!=nt: raise ValueError('Unsupported multi-disk ZIP')
    entries=[]; p=cdoff
    for _ in range(nt):
        if struct.unpack_from('<I',data,p)[0]!=CENTRAL: raise ValueError('Bad central entry')
        fixed=bytearray(data[p:p+46]); nl,el,cl=struct.unpack_from('<HHH',fixed,28)
        name=data[p+46:p+46+nl]; extra=data[p+46+nl:p+46+nl+el]; comment=data[p+46+nl+el:p+46+nl+el+cl]
        off=struct.unpack_from('<I',fixed,42)[0]; entries.append(dict(fixed=fixed,name=name,extra=extra,comment=comment,off=off)); p+=46+nl+el+cl
    if p!=cdoff+cdsize: raise ValueError('Central directory size mismatch')
    output=bytearray(); offsets={}; extras={}
    for x in sorted(entries,key=lambda e:e['off']):
        off=x['off']
        if struct.unpack_from('<I',data,off)[0]!=LOCAL: raise ValueError('Bad local header')
        h=bytearray(data[off:off+30]); flags=struct.unpack_from('<H',h,6)[0]; method=struct.unpack_from('<H',h,8)[0]
        nl,el=struct.unpack_from('<HH',h,26); name=data[off+30:off+30+nl]; oldextra=data[off+30+nl:off+30+nl+el]
        csize=struct.unpack_from('<I',x['fixed'],20)[0]; ds=off+30+nl+el; de=ds+csize; descriptor=b''
        if flags&8: descriptor=data[de:de+(16 if data[de:de+4]==b'PK\x07\x08' else 12)]
        newoff=len(output); extra=strip(oldextra)
        if method==0:
            pad=(-(newoff+30+nl+len(extra)+4))%4
            extra+=struct.pack('<HH',ALIGN,pad)+b'\0'*pad
        struct.pack_into('<H',h,28,len(extra)); output.extend(h); output.extend(name); output.extend(extra); output.extend(data[ds:de]); output.extend(descriptor)
        offsets[off]=newoff; extras[off]=extra
    newcd=len(output)
    for x in entries:
        h=bytearray(x['fixed']); base=strip(x['extra']); localextra=extras[x['off']]
        h[30:32]=struct.pack('<H',len(localextra))
        struct.pack_into('<I',h,42,offsets[x['off']])
        output.extend(h); output.extend(x['name']); output.extend(localextra); output.extend(x['comment'])
    newsize=len(output)-newcd; eocd[12:16]=struct.pack('<I',newsize); eocd[16:20]=struct.pack('<I',newcd)
    output.extend(eocd); output.extend(data[ep+22:ep+22+clen]); a.output.write_bytes(output)
    print('Aligned:',a.output)

if __name__=='__main__': main()
