"""Áp các chỉnh sửa đã đối soát với file gốc (payment, cấp đơn Offline, SME) vào build/data.js.
Chạy SAU update_delta.py và TRƯỚC build_perm.py:
    python src/update_delta.py ...   ->   python src/doi_soat.py   ->   python src/build_perm.py nhanvien_phancap.xlsx
Quy tắc 21/12: chỉ tính đơn có tiền; đơn hủy / cấp lỗi do update_delta.py bỏ, bước này không thêm lại.
Đọc  build/doi_soat.json : bo (bỏ dòng), doi (sửa dòng), them (thêm dòng), loss (đơn đưa vào trang Loss report).
Chạy lại nhiều lần không bị áp hai lần: dòng không còn khớp thì bỏ qua, dòng đã có thì không thêm."""
import json,sys,time,collections as C
P='build/data.js';O=sys.argv[1] if len(sys.argv)>1 else 'build/doi_soat.json'
D=json.load(open(P,encoding='utf-8'));S=json.load(open(O,encoding='utf-8'))
R,K,dic,AN=D['R'],D['K'],D['dic'],D['an']
so=lambda i:(K[i][0] if K[i] else '')
ky=lambda i:(so(i),R[i][8],R[i][6],R[i][7])
def vi_tri():
    m=C.defaultdict(list)
    for i in range(len(R)):m[ky(i)].append(i)
    return m
def ma(q,ten):
    if ten not in dic[q]:
        dic[q].append(ten)
        if q in D['qt']:D['qt'][q].append(-1)
        if q=='ch':D['chg'][str(len(dic[q])-1)]='Khác'
    return dic[q].index(ten)
dem=C.Counter();m=vi_tri()
for o in S['doi']:
    L=m.get(tuple(o['dong']),[])
    if not L:dem['sửa: không thấy']+=1;continue
    i=L.pop(0);r=R[i]
    if 'ym' in o:r[6],r[7]=o['ym'],o['ngay']
    if 'sp' in o:r[2]=ma('sp',o['sp'])
    if 'lb' in o:r[1]=ma('lb',o['lb'])
    if 'nbh' in o:r[13]=ma('nbh',o['nbh'])
    if 'hd' in o:K[i]=[o['hd']]+list(K[i][1:] if K[i] else ['',''])
    dem['sửa']+=1
m=vi_tri();bo=set()
for o in S['bo']:
    L=m.get(tuple(o['dong']),[])
    if o['vi'].startswith('trùng') and len(L)<2:L=[]          # chỉ bỏ khi dòng còn lại vẫn có mặt
    if not L:dem['bỏ: không thấy']+=1;continue
    # giữ dòng Online có mã hệ thống (nằm sau khi nạp), bỏ dòng nhập tay
    i=min(L,key=lambda x:R[x][9]) if len(L)>1 else L[0];L.remove(i);bo.add(i);dem['bỏ']+=1
R[:]=[r for i,r in enumerate(R) if i not in bo];K[:]=[k for i,k in enumerate(K) if i not in bo]
co=C.Counter(ky(i) for i in range(len(R)));can=C.Counter();cohd={so(i) for i in range(len(R))}-{''}
coSME=C.Counter((R[i][6],R[i][8]) for i in range(len(R)) if not so(i))
for o in S['them']:
    k=(o['hd'],o['phi'],o['ym'],o['ngay']);can[k]+=1
    if co[k]>=can[k]:dem['thêm: đã có']+=1;continue
    if o['hd'] and o['hd'] in cohd:dem['thêm: số HĐ đã có ở ngày/tháng khác, bỏ qua']+=1;continue   # bản build mới có thể đã tự thêm
    if not o['hd'] and coSME[(o['ym'],o['phi'])]:dem['thêm: đợt SME đã có, bỏ qua']+=1;continue
    ai=o['ai']
    if ai>=0 and not(ai<len(AN) and AN[ai]==o['an']):ai=AN.index(o['an']) if AN.count(o['an'])==1 else -1
    R.append([ma('ch',o['ch']),ma('lb',o['lb']),ma('sp',o['sp']),ma('q3',o['q3']),ma('q2',o['q2']),ma('q1',o['q1']),o['ym'],o['ngay'],o['phi'],o['on'],0,o['tt'],ai,ma('nbh',o['nbh']),1])
    K.append([o['hd'],o['kh'],o['kd']] if o['hd'] else None);dem['thêm']+=1
D['loss']=S['loss'];D['upd']=time.strftime('%Y-%m-%d %H:%M')
if 'đối soát' not in D.get('note',''):D['note']=D.get('note','')+' · Đã đối soát với payment, cấp đơn và SME'
json.dump(D,open(P,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(dict(dem));t=C.defaultdict(lambda:[0,0])
for r in R:t[r[6]][0]+=1;t[r[6]][1]+=r[8]
for y in sorted(t)[-12:]:print('T%d/%d'%(y%12+1,y//12),t[y][0],f'{t[y][1]:,}')
