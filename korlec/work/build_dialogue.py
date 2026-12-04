"""spec v8: dialogue_S*.json 병합 검증 → 게시용 최종 엑셀(장면 시트에 대화 열) 생성."""
import json,glob,re,sys,openpyxl
from openpyxl.styles import Font,Alignment,PatternFill
B='/home/user/my-blog/korlec/'
X=B+'out/korlec_생활한국어_게시용_최종.xlsx'
wb=openpyxl.load_workbook(X)
ws=wb['장면']
hdr=[c.value for c in ws[1]]
dlg={}
for f in sorted(glob.glob(B+'work/dialogue_S*.json')): dlg.update(json.load(open(f,encoding='utf-8')))
sc={}
for f in glob.glob(B+'work/scenes_S*.json'):
    for no,u in json.load(open(f,encoding='utf-8')).items():
        for k,s in u['scenes'].items(): sc[(no,k)]=(s['cast'],u['roster'])
LINE=re.compile(r'^([^:“”"]{1,12}): "([^"“”]+)"$')
bad=[];n=0;multi=multi_d=0;stat={'1':0,'2':0,'3':0}
rows=list(ws.iter_rows(min_row=2))
if '대화' in hdr: ws.delete_cols(hdr.index('대화')+1)
ws.cell(1,5,'대화')
for r in rows:
    no,_,k,txt=[c.value for c in r[:4]]
    L=dlg.get(no,{}).get(k)
    if L is None: bad.append(f'{no} {k} 키 없음');L=[]
    if L and re.search(r'[“”"]',txt): bad.append(f'{no} {k} 내용에 이미 대사')
    for ln in L:
        m=LINE.match(ln)
        if not m: bad.append(f'{no} {k} 형식 {ln}')
        elif len(ln)>62: bad.append(f'{no} {k} 길이 {ln}')
    if len(L)>3: bad.append(f'{no} {k} 줄수')
    for d in re.findall(r'\d+',' '.join(L)):
        if d not in txt: bad.append(f'{no} {k} 새 숫자 {d}')
    if L: n+=1;stat[str(len(L))]+=1
    cast=sc[(no,k)][0]
    if len(cast)>=2 and not re.search(r'[“”"]',txt):
        multi+=1;multi_d+=bool(L)
    ws.cell(r[0].row,5,'\n'.join(L) if L else None)
c=ws.cell(1,5);c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='444444')
ws.column_dimensions['E'].width=60
for r in ws.iter_rows(min_row=2): r[4].alignment=Alignment(wrap_text=True,vertical='top')
ws.auto_filter.ref=ws.dimensions
print('대화 있는 컷',n,'/ 줄수분포',stat,'/ 화면 2인 이상(대사 없는 원문) 중 대화',multi_d,'/',multi)
print('위반',len(bad));print(*bad[:30],sep='\n')
if '--save' in sys.argv and not bad: wb.save(X);print('saved')
