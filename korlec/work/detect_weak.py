"""v9: 약한 대화 컷 탐지 → work/weak_candidates.json"""
import json,glob,re,openpyxl
B='/home/user/my-blog/korlec/'
ws=openpyxl.load_workbook(B+'out/korlec_생활한국어_게시용_최종.xlsx')['장면']
def g3(s):
    s=re.sub(r'[\s.,?!"“”]','',s);return {s[i:i+3] for i in range(len(s)-2)} or {s}
FUT=re.compile(r'(드리겠습니다|드릴게요|드려요|줄게요|도와드리겠습니다|확인해 볼게요|들어 볼게요)[.?!]?"$')
VAGUE=re.compile(r'"[^"]*(이 작품|이 방식|이 음료|이 시간|이 좌석|이쪽|이거|이것|이렇게|이런 |이 정도|여기예요|이 장르|이 책|이 곡|이 버튼|이 입구|이 기기)')
res={};cnt={}
for r in ws.iter_rows(min_row=2,values_only=True):
    no,_,k,txt,d=r[:5]
    if not d: continue
    L=d.split('\n');tags=[]
    sp=[l.split(':')[0] for l in L]
    if len(L)==1: tags.append('S1단일줄')
    if len(set(sp))==1 and len(L)>1: tags.append('S2한화자')
    ct=g3(txt);body=' '.join(re.findall(r'"([^"]+)"',d));bt=g3(body)
    ov=len(ct&bt)/max(1,len(bt))
    if ov>=0.6: tags.append('E되풀이')
    if any(FUT.search(l) for l in L if not l.startswith(sp[0]+':') or len(set(sp))==1): tags.append('F예고형')
    if VAGUE.search(d): tags.append('V모호지시')
    if tags: res.setdefault(no,{})[k]=tags
    for t in tags: cnt[t]=cnt.get(t,0)+1
json.dump(res,open(B+'work/weak_candidates.json','w'),ensure_ascii=False,indent=1)
n=sum(len(v) for v in res.values())
print(cnt,'컷',n,'단원',len(res))
