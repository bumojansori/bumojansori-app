"""부모고사 문제를 검사하고 index.html 에 넣는다.
사용법: python3 gosa/build.py          (검사 + 넣기)
        python3 gosa/build.py --check  (검사만)
"""
import json,glob,os,re,sys,datetime as dt
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W={os.path.basename(f)[:-5]:json.load(open(f,encoding='utf-8')) for f in sorted(glob.glob(R+'/gosa/weeks/*.json'))}
bad=[];seen={}
for k,b in W.items():
    d=dt.date.fromisoformat(k)
    if d.weekday()!=0 and k!='2027-01-01':bad.append(f'{k}: 월요일이 아님')
    if len(b)!=6:bad.append(f'{k}: 시기가 6개가 아님');continue
    lng=0
    for i,qs in enumerate(b):
        if len(qs)!=10:bad.append(f'{k} 시기{i}: 문제가 {len(qs)}개')
        for q in qs:
            if len(q)!=5 or not all(isinstance(x,str) and x.strip() for x in q):bad.append(f'{k} 시기{i}: 칸이 5개가 아님 {q}');continue
            if len(set(q[1:4]))!=3:bad.append(f'{k}: 보기가 겹침 {q[0]}')
            if re.search(r'[<>`]|\$\{|</',''.join(q)):bad.append(f'{k}: 쓸 수 없는 글자 {q[0]}')
            n=re.sub(r'\W','',q[0])
            if (i,n) in seen:bad.append(f'{k} 시기{i}: {seen[i,n]}와 같은 문제 {q[0]}')
            seen[i,n]=k
            o=max(len(q[2]),len(q[3]));lng+=len(q[1])>o
            if len(q[1])>o+9:bad.append(f'{k}: 정답만 너무 김 {q[1]}')
            if max(map(len,q[:4]))>34 or len(q[4])>110:bad.append(f'{k}: 너무 김 {q[0]}')
    print(k,'정답이 가장 긴 문제',lng,'/ 60')
    if lng>42:bad.append(f'{k}: 정답이 가장 긴 문제가 너무 많음({lng}), 42 이하로')
if bad:print('\n'.join(bad));sys.exit('검사 실패, 넣지 않음')
ks=sorted(W);d=dt.date.fromisoformat(ks[0])
mo=sorted({k[:7] for k in ks})[-4:]          # 앱이 무거워지지 않게 최근 넉 달만 넣는다
use={k:W[k] for k in ks if k[:7] in mo}
if '--check' in sys.argv:print('검사 통과',len(W),'주');sys.exit()
p=R+'/index.html';s=open(p,encoding='utf-8').read()
a=s.index('const MX=');z=s.index('const WKS=',a)
assert s.count('const MX=')==1 and s.count('const WKS=')==1
new='const MX={\n'+',\n'.join(f"'{k}':"+json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('],[','],\n[') for k,v in use.items())+'};\n'
open(p,'w',encoding='utf-8').write(s[:a]+new+s[z:]);print('넣음:',', '.join(use))
