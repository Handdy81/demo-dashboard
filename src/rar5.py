"""Giải nén RAR5 (không mã hóa, method 1-5) bằng Python thuần, dùng khi máy chưa có WinRAR/7-Zip.
Chạy: python src/rar5.py <file.rar> <thu_muc_dich>"""
import zlib,sys,os,struct
NC,DC,LDC,RC=306,64,16,44
def vint(b,p):
    r=0;s=0
    while True:
        x=b[p];p+=1;r|=(x&0x7f)<<s;s+=7
        if not x&0x80:return r,p
def build(lens):
    ml=max(lens) if lens else 0
    if ml==0:return None
    cnt=[0]*(ml+2)
    for l in lens:
        if l:cnt[l]+=1
    code=0;first=[0]*(ml+2)
    for l in range(1,ml+1):
        code=(code+(cnt[l-1] if l>1 else 0))<<1
        first[l]=code
    tab=[0]*(1<<ml);cur=first[:]
    for s,l in enumerate(lens):
        if l:
            c=cur[l];cur[l]+=1
            lo=c<<(ml-l);hi=(c+1)<<(ml-l)
            tab[lo:hi]=[(s<<4)|l]*(hi-lo)
    return (tab,ml)
class Bits:
    def __init__(s,data):
        s.d=data;s.pos=0
    def peek(s,k):
        p=s.pos;b=s.d[p>>3:(p>>3)+5]
        b=b+b'\0'*(5-len(b))
        v=int.from_bytes(b,'big')
        return (v>>(40-(p&7)-k))&((1<<k)-1)
    def get(s,k):
        v=s.peek(k);s.pos+=k;return v
    def sym(s,t):
        tab,ml=t
        e=tab[s.peek(ml)];s.pos+=e&15;return e>>4
def unpack(data,usize):
    B=Bits(data);out=bytearray();old=[0,0,0,0];lastlen=0
    while True:
        B.pos=(B.pos+7)&~7
        flags=B.get(8);bc=((flags>>3)&3)+1
        B.get(8);bs=0
        for i in range(bc):bs+=B.get(8)<<(i*8)
        bbits=(flags&7)+1;start=B.pos>>3;last=(flags&0x40)!=0
        if flags&0x80:
            i=0
            L=[0]*20
            while i<20:
                l=B.get(4)
                if l==15:
                    z=B.get(4)
                    if z==0:L[i]=15;i+=1
                    else:
                        z+=2
                        while z>0 and i<20:L[i]=0;i+=1;z-=1
                else:L[i]=l;i+=1
            BD=build(L);T=[0]*(NC+DC+LDC+RC);i=0
            while i<len(T):
                n=B.sym(BD)
                if n<16:T[i]=n;i+=1
                elif n<18:
                    N=B.get(3)+3 if n==16 else B.get(7)+11
                    while N>0 and i<len(T):T[i]=T[i-1];i+=1;N-=1
                else:
                    N=B.get(3)+3 if n==18 else B.get(7)+11
                    while N>0 and i<len(T):T[i]=0;i+=1;N-=1
            LD=build(T[:NC]);DD=build(T[NC:NC+DC]);LDD=build(T[NC+DC:NC+DC+LDC]);RD=build(T[NC+DC+LDC:])
        endbit=(start+bs-1)*8+bbits
        while B.pos<endbit:
            ms=B.sym(LD)
            if ms<256:out.append(ms);continue
            if ms==256:raise Exception('filter không hỗ trợ')
            if ms>=262:
                sl=ms-262
                if sl<8:lb=0;ln=2+sl
                else:lb=sl//4-1;ln=2+((4|(sl&3))<<lb)
                if lb:ln+=B.get(lb)
                ds=B.sym(DD);dist=1
                if ds<4:db=0;dist+=ds
                else:db=ds//2-1;dist+=(2|(ds&1))<<db
                if db:
                    if db>=4:
                        if db>4:dist+=B.get(db-4)<<4
                        dist+=B.sym(LDD)
                    else:dist+=B.get(db)
                if dist>0x100:
                    ln+=1
                    if dist>0x2000:
                        ln+=1
                        if dist>0x40000:ln+=1
                old=[dist]+old[:3];lastlen=ln
            elif ms==257:
                if lastlen==0:continue
                ln=lastlen;dist=old[0]
            else:
                dn=ms-258;dist=old[dn];old=[dist]+old[:dn]+old[dn+1:]
                sl=B.sym(RD)
                if sl<8:lb=0;ln=2+sl
                else:lb=sl//4-1;ln=2+((4|(sl&3))<<lb)
                if lb:ln+=B.get(lb)
                lastlen=ln
            s0=len(out)-dist
            if dist>=ln:out+=out[s0:s0+ln]
            else:
                for k in range(ln):out.append(out[s0+k])
        if last:break
    return bytes(out)
def extract(path,outdir):
    d=open(path,'rb').read();p=8;res=[]
    while p<len(d):
        p+=4;hs,p=vint(d,p);st=p;t,p=vint(d,p);fl,p=vint(d,p)
        if fl&1:ex,p=vint(d,p)
        data=0
        if fl&2:data,p=vint(d,p)
        if t==2:
            ff,p=vint(d,p);us,p=vint(d,p);at,p=vint(d,p)
            if ff&2:p+=4
            crc=None
            if ff&4:crc=struct.unpack('<I',d[p:p+4])[0];p+=4
            ci,p=vint(d,p);ho,p=vint(d,p);nl,p=vint(d,p);name=d[p:p+nl].decode('utf8')
            blob=d[st+hs:st+hs+data]
            meth=(ci>>7)&7
            o=blob if meth==0 else unpack(blob,us)
            ok=(len(o)==us and (crc is None or zlib.crc32(o)==crc))
            print(name[:50],us,len(o),'CRC OK' if ok else 'CRC FAIL',flush=True)
            open(os.path.join(outdir,name),'wb').write(o);res.append(name)
        p=st+hs+data
        if t==5:break
    return res
if __name__=='__main__':extract(sys.argv[1],sys.argv[2])
