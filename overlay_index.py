import fitz,re,json,collections
from pathlib import Path
D=fitz.open('input/Bangladesh-National-Building-Code-2020-compressed.pdf')
f=Path('assets/data/code.js')
data=json.loads(f.read_text()[12:-1])
num=r'(?:\d{1,2}\.[A-Z]\.\d+(?:\.\d+){0,4}|[A-Z]\.\d+(?:\.\d+){0,6}|\d{1,2}(?:\.\d{1,3}){1,6})'
patterns=[
 ('chapter',re.compile(r'\bChapter\s+(\d{1,2})\s*[,;]?\s*(?:of\s+)?Part\s+([IVX]+|\d{1,2})\b',re.I)),
 ('chapterrev',re.compile(r'\bPart\s+([IVX]+|\d{1,2})\s*[,;:]?\s*Chapter\s+(\d{1,2})\b',re.I)),
 ('caption',re.compile(r'\b(Table|Fig(?:ure)?s?\.?|Eq(?:uation)?s?\.?)\s*\(?(%s)\)?'%num,re.I)),
 ('clause',re.compile(r'\b(?:Sections?|Secs?\.?|Clauses?|Subsections?)\s*(%s|\d{1,2})(?!\d|\.\d)'%num,re.I)),
 ('clause',re.compile(r'§\s*(%s|\d{1,2})(?!\d|\.\d)'%num,re.I)),
 ('appendix',re.compile(r'\bAppendix\s+([A-Z])\b',re.I)),
 ('chapter',re.compile(r'\bChapter\s+(\d{1,2})\b',re.I)),
 ('part',re.compile(r'\bPart\s+([IVX]+|\d{1,2})\b',re.I)),
]
def roman(s):
 if s.isdigit():return int(s) if 1<=int(s)<=10 else 0
 return {'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7,'VIII':8,'IX':9,'X':10}.get(s.upper(),0)
def local_part(text,a,b):
 m=re.match(r'^\s*[,;:]?\s*(?:of\s+(?:the\s+)?)?Part\s+([IVX]+|\d{1,2})\b',text[b:b+70],re.I)
 if m:return roman(m[1])
 m=re.search(r'Part\s+([IVX]+|\d{1,2})\s*[,;:]?\s*(?:Chapter\s+\d+\s*[,;:]?\s*)?(?:Secs?\.?|Sections?|Appendix|Chapter)?\s*$',text[max(0,a-55):a],re.I)
 return roman(m[1]) if m else 0
overlay=[]; eq=[]
for i,p in enumerate(D):
 words=p.get_text('words',sort=False)
 # Build flattened lines, preserving positions so references remain tappable on original-layout pages.
 ls=collections.defaultdict(list)
 for w in words:ls[(w[5],w[6])].append(w)
 out=[]
 for line in ls.values():
  line.sort(key=lambda w:w[7]);tx='';offsets=[]
  for w in line:
   if tx:tx+=' '
   a=len(tx);tx+=w[4];offsets.append((a,len(tx),w))
  if not tx:continue
  y=min(w[1] for w in line);x=min(w[0] for w in line)
  if y<66 or y>730:continue
  # Equation labels are usually right-aligned parentheses, not text captions.
  m=re.search(r'\(\s*(\d{1,2}\.(?:[A-Z]|\d{1,2})\.\d+(?:\.\d+)?)\s*\)\s*$',tx)
  if m:
   ws=[w for a,b,w in offsets if a<m.end() and b>m.start()]
   if ws and min(w[0] for w in ws)>380:
    eq.append(['Equation',m[1],i+1,round(min(w[1] for w in ws)/p.rect.height,4),'Equation '+m[1]])
  found=[]
  for kind,pat in patterns:
   for m in pat.finditer(tx):
    a,b=m.span()
    if any(a<q[1] and b>q[0] for q in found):continue
    pp=local_part(tx,a,b);k=m[1].upper();typ=kind
    if kind=='caption':
     typ='table' if k.startswith('TABLE') else 'figure' if k.startswith('FIG') else 'equation';k=m[2].upper()
    elif kind=='chapter' and len(m.groups())==2:pp=roman(m[2])
    elif kind=='chapterrev':typ='chapter';pp=roman(m[1]);k=m[2]
    elif kind=='part':pp=roman(k);k=str(pp)
    if kind=='part' and not pp:continue
    found.append((a,b,typ,k,pp))
  # Also follow reference lists separated by "and", comma, or "to" on the same line.
  for m in re.finditer(r'(?<![\w.])('+num+r')(?!\d|\.\d)',tx,re.I):
   a,b=m.span()
   if any(a<q[1] and b>q[0] for q in found):continue
   prev=max((q for q in found if q[1]<=a and a-q[1]<=24),key=lambda q:q[1],default=None)
   if prev and prev[2] in ('clause','table','figure','equation') and re.fullmatch(r'\s*(?:(?:,|;|and|or|to|through|–|—|-|&)\s*)+',tx[prev[1]:a],re.I):
    found.append((a,b,prev[2],m[1].upper(),local_part(tx,a,b) or prev[4]))
   elif re.search(r'(?:see|refer\s+to|specified\s+in)\s*$',tx[max(0,a-35):a],re.I):
    found.append((a,b,'clause',m[1].upper(),local_part(tx,a,b)))
  for a,b,typ,k,pp in found:
   ws=[w for l,r,w in offsets if l<b and r>a]
   if not ws:continue
   x0=min(w[0] for w in ws)/p.rect.width;y0=min(w[1] for w in ws)/p.rect.height
   x1=max(w[2] for w in ws)/p.rect.width;y1=max(w[3] for w in ws)/p.rect.height
   out.append([round(x0,4),round(y0,4),round(x1-x0,4),round(y1-y0,4),typ,k,pp,tx[a:b]])
 overlay.append(out)
 if (i+1)%500==0:print(i+1,'links',sum(map(len,overlay)),'eq',len(eq),flush=True)
# Remove duplicates from geometry and existing captions.
seen={(c[0],c[1],c[2],c[3]) for c in data['captions']}
for c in eq:
 k=(c[0],c[1],c[2],c[3])
 if k not in seen:data['captions'].append(c);seen.add(k)
f.write_text('window.BNBC='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';',encoding='utf-8')
Path('assets/data/overlays.js').write_text('window.BNBC_LINKS='+json.dumps(overlay,ensure_ascii=False,separators=(',',':'))+';',encoding='utf-8')
print('TOTAL',len(overlay),sum(map(len,overlay)),len(eq),'caption candidates',len(data['captions']))
