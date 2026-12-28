import fitz,json,re,collections,bisect,unicodedata
from pathlib import Path
D=fitz.open('input/Bangladesh-National-Building-Code-2020-compressed.pdf')
raw=json.load(open('raw_pages.json'))
parts=[
(1,'General provisions','সাধারণ বিধান'),(2,'Administration & enforcement','প্রশাসন ও বাস্তবায়ন'),(3,'General building requirements','ভবনের সাধারণ প্রয়োজনীয়তা'),(4,'Fire protection','অগ্নি সুরক্ষা'),(5,'Building materials','নির্মাণসামগ্রী'),(6,'Structural design','কাঠামোগত নকশা'),(7,'Construction practices & safety','নির্মাণপদ্ধতি ও নিরাপত্তা'),(8,'Building services','ভবনের সেবাব্যবস্থা'),(9,'Existing buildings','বিদ্যমান ভবন'),(10,'Signs & outdoor displays','সাইন ও বহিরাঙ্গন প্রদর্শন')]
# Page boundary numbers refer to the uploaded PDF, not gazette folios. Shared transition
# pages may contain the end of the preceding chapter as well as a new chapter.
chapters={
1:[(1,1,'Title, purpose, scope, etc.','শিরোনাম, উদ্দেশ্য ও পরিধি'),(2,4,'Definitions','সংজ্ঞা'),(3,9,'Abbreviations','সংক্ষিপ্ত রূপ')],
2:[(1,13,'Purpose and applicability','উদ্দেশ্য ও প্রযোজ্যতা'),(2,15,'Establishment of authority, etc.','কর্তৃপক্ষ প্রতিষ্ঠা'),(3,23,'Permits and inspections','অনুমতি ও পরিদর্শন')],
3:[(1,40,'General building requirements','ভবনের সাধারণ প্রয়োজনীয়তা'),(2,81,'Classification based on occupancy','ব্যবহারভিত্তিক শ্রেণিবিন্যাস'),(3,165,'Construction types based on fire resistance','অগ্নি প্রতিরোধভিত্তিক নির্মাণ শ্রেণি'),(4,182,'Energy efficiency and sustainability','জ্বালানি দক্ষতা ও টেকসইতা')],
4:[(1,278,'General provisions','সাধারণ বিধান'),(2,286,'Precautionary requirements','সতর্কতামূলক ব্যবস্থা'),(3,299,'Means of egress','নিরাপদ বহির্গমন'),(4,322,'Equipment and in-built facilities standards','সরঞ্জাম ও স্থায়ী সুবিধার মান'),(5,345,'Fire detection and extinguishing systems','আগুন শনাক্তকরণ ও নির্বাপণ')],
5:[(1,378,'Scope and definitions','পরিধি ও সংজ্ঞা'),(2,381,'Building materials','নির্মাণসামগ্রী')],
6:[(1,478,'Definitions and general requirements','সংজ্ঞা ও সাধারণ প্রয়োজনীয়তা'),(2,515,'Loads on buildings and structures','ভবন ও কাঠামোর ভার'),(3,690,'Soils and foundations','মাটি ও ভিত্তি'),(4,818,'Bamboo structures','বাঁশের কাঠামো'),(5,843,'Concrete material','কংক্রিট উপকরণ'),(6,871,'Strength design of reinforced concrete structures','রডযুক্ত কংক্রিটের শক্তিভিত্তিক নকশা'),(7,999,'Masonry structures','গাঁথুনি কাঠামো'),(8,1065,'Detailing of reinforcement in concrete structures','কংক্রিটে রডের ডিটেইলিং'),(9,1128,'Prestressed concrete structures','প্রি-স্ট্রেসড কংক্রিট কাঠামো'),(10,1185,'Steel structures','ইস্পাত কাঠামো'),(11,1481,'Timber structures','কাঠের কাঠামো'),(12,1542,'Ferrocement structures','ফেরোসিমেন্ট কাঠামো'),(13,1573,'Steel-concrete composite structural members','ইস্পাত-কংক্রিট যৌগিক কাঠামো')],
7:[(1,1817,'Constructional responsibilities and practices','নির্মাণের দায়িত্ব ও পদ্ধতি'),(2,1835,'Storage, stacking and handling','সংরক্ষণ, স্তূপীকরণ ও স্থানান্তর'),(3,1857,'Safety during construction','নির্মাণকালীন নিরাপত্তা'),(4,1900,'Demolition work','ভাঙার কাজ'),(5,1913,'Maintenance, repairs, retrofitting and strengthening','রক্ষণাবেক্ষণ, মেরামত ও শক্তিশালীকরণ')],
8:[(1,1933,'Electrical and electronic engineering services','বিদ্যুৎ ও ইলেকট্রনিক সেবা'),(2,2046,'Air-conditioning, heating and ventilation','শীতাতপ, উত্তাপন ও বায়ুচলাচল'),(3,2128,'Building acoustics','ভবনের শব্দবিজ্ঞান'),(4,2170,'Lifts, escalators and moving walks','লিফট, এস্কেলেটর ও চলন্ত পথ'),(5,2227,'Water supply','পানি সরবরাহ'),(6,2272,'Sanitary drainage','পয়ঃনিষ্কাশন'),(7,2328,'Rainwater management','বৃষ্টির পানি ব্যবস্থাপনা'),(8,2346,'Fuel gas supply','জ্বালানি গ্যাস সরবরাহ')],
9:[(1,2423,'Applicability and implementation','প্রযোজ্যতা ও বাস্তবায়ন'),(2,2426,'Evaluation and compliance','মূল্যায়ন ও বিধি অনুসরণ'),(3,2431,'Conservation','সংরক্ষণ')],
10:[(1,2440,'Scope and general','পরিধি ও সাধারণ বিধান'),(2,2453,'General requirements','সাধারণ প্রয়োজনীয়তা'),(3,2456,'Specific requirements for signs','সাইন সম্পর্কিত বিশেষ বিধান')]
}
app_starts={2:[34,35,36,37,38,39],3:[195,201,215,220,257,261],4:[358,370,375],6:[1604,1614,1618,1620,1654,1657,1672,1678,1684,1699,1729,1770,1774,1782,1786,1793,1794,1802,1808,1813,1815],7:[1930],8:[2370,2372,2376,2379,2380,2384,2385,2387,2389,2390,2391,2394,2396,2397,2398,2414,2415,2416,2417,2419,2420,2421,2422],10:[2464]}
app_titles={
2:[('Land use/development/building permit form','ভূমি ব্যবহার ও নির্মাণ অনুমতি'),('Certificate of supervision','তদারকি সনদ'),('Sanction or refusal of permit','অনুমতি বা প্রত্যাখ্যান'),('Appeal against refusal','প্রত্যাখ্যানের বিরুদ্ধে আপিল'),('Completion certificate','সমাপ্তি সনদ'),('Occupancy certificate','ব্যবহার সনদ')],
3:[('Planning and development control','পরিকল্পনা ও উন্নয়ন নিয়ন্ত্রণ'),('Minimum standard housing','ন্যূনতম মানের আবাসন'),('Cluster housing planning','গুচ্ছ আবাসন পরিকল্পনা'),('Universal accessibility','সবার জন্য প্রবেশগম্যতা'),('Building types and property lines','ভবন ও সম্পত্তির সীমানা'),('Road hierarchy and parking','সড়ক শ্রেণি ও পার্কিং')],
4:[('Fire drill and evacuation','অগ্নি মহড়া ও সরিয়ে নেওয়া'),('Fire venting in industrial/storage buildings','শিল্প ও গুদামে আগুনের বায়ু নির্গমন'),('Fire detection system siting','আগুন শনাক্তকরণ ব্যবস্থা')],
6:[('SI, MKS and US customary unit equivalents','একক রূপান্তর'),('Local geology and earthquake occurrence','স্থানীয় ভূতত্ত্ব ও ভূমিকম্প'),('Alternative base shear parameters','বিকল্প ভিত্তি শিয়ার পরামিতি'),('Soil exploration and sampling','মাটি অনুসন্ধান ও নমুনা'),('Expansive soil criteria','প্রসারণশীল মাটি'),('Pile foundation construction','পাইল ভিত্তি নির্মাণ'),('Pile and shaft axial capacity methods','পাইল ও শ্যাফটের অক্ষীয় ধারণক্ষমতা'),('Soils and foundations references','মাটি ও ভিত্তির সূত্র'),('Strut-and-tie models','স্ট্রাট-টাই মডেল'),('Working stress design of RC','কংক্রিটের কার্যকরী চাপ নকশা'),('Anchoring to concrete','কংক্রিটে অ্যাঙ্করিং'),('Steel reinforcement information','রডের তথ্য'),('Special types of stairs','বিশেষ সিঁড়ি'),('Prequalified beam-column connections','পূর্বযোগ্য বিম-কলাম সংযোগ'),('Quality assurance plan','গুণমান নিশ্চিতকরণ'),('Seismic design coefficients','ভূমিকম্প নকশার সহগ'),('Cyclic tests of connections','সংযোগের চক্রাকার পরীক্ষা'),('Cyclic tests of buckling-restrained braces','ব্রেসের চক্রাকার পরীক্ষা'),('Welding provisions','ওয়েল্ডিং বিধান'),('Notch toughness verification','নচ টাফনেস যাচাই'),('Ferrocement reinforcement mesh','ফেরোসিমেন্ট জাল রড')],
7:[('Electrical equipment maintenance','বিদ্যুৎ সরঞ্জাম রক্ষণাবেক্ষণ')],
8:[('Maximum demand and diversity','সর্বোচ্চ চাহিদা ও বৈচিত্র্য'),('Conductor sizes','পরিবাহীর আকার'),('Electrical completion certificate','বিদ্যুৎ কাজের সমাপ্তি সনদ'),('Noise and sound insulation criteria','শব্দ ও শব্দ নিরোধক'),('STC, aural field and space','শব্দ সঞ্চালন শ্রেণি ও স্থান'),('Acoustics activity flow','শব্দবিজ্ঞান কার্যপ্রবাহ'),('Acoustical planning checklist','শব্দ পরিকল্পনা চেকলিস্ট'),('Noise levels and evaluation','শব্দমাত্রা ও মূল্যায়ন'),('PSA and liveliness','শব্দ পরিবেশ'),('Speech privacy analysis sheet','কথোপকথন গোপনীয়তা'),('Sound absorption coefficients','শব্দ শোষণ সহগ'),('Lift and escalator particulars','লিফট ও এস্কেলেটরের বিবরণ'),('Water supply permit application','পানি সরবরাহ অনুমতি'),('Water supply completion certificate','পানি সরবরাহ সমাপ্তি সনদ'),('Cold water distribution pipe sizing','ঠান্ডা পানির পাইপের আকার'),('Domestic water quality','গৃহস্থালি পানির মান'),('Drainage and sanitation permit','নিষ্কাশন ও স্যানিটেশন অনুমতি'),('One-hour rainfall','এক ঘণ্টার বৃষ্টিপাত'),('Septic tank design guideline','সেপটিক ট্যাংক নকশা নির্দেশিকা'),('Drainage completion certificate','নিষ্কাশন সমাপ্তি সনদ'),('Flat surface catchment area','সমতল তলের পানি সংগ্রহ ক্ষেত্র'),('Gas supply system work','গ্যাস সরবরাহের কাজ'),('Piping installation documents','পাইপ স্থাপনের নথি')],
10:[('Outdoor sign permit application','বহিরাঙ্গন সাইন স্থাপনের অনুমতি')]
}
sections=[]
for part, chs in chapters.items():
 for num,page,title,bn in chs:sections.append({'part':part,'kind':'chapter','id':str(num),'p':page,'title':title,'bn':bn})
 for i,p in enumerate(app_starts.get(part,[])):
  title,bn=app_titles[part][i]
  sections.append({'part':part,'kind':'appendix','id':chr(65+i),'p':p,'title':title,'bn':bn})
sections.sort(key=lambda s:s['p'])
for i,s in enumerate(sections):s['end']=sections[i+1]['p']-1 if i+1<len(sections) else len(D)
# Some transition pages contain two headings; infer context by number prefix when needed.
starts=[s['p'] for s in sections]
def page_section(p):return sections[bisect.bisect_right(starts,p)-1]
def clean(t):
 t=t.replace('\uf0be','—').replace('\u00ad','')
 t=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ufffd]', '�', t)
 return re.sub(r'[ \t]+',' ',t)
def strip_header(t):
 lines=t.splitlines();out=[]
 for i,l in enumerate(lines):
  a=l.strip()
  if i<8 and ('†M‡RU' in l or '†deªæ' in l or re.fullmatch(r'\d{4}',a) or not a):continue
  out.append(l)
 return clean('\n'.join(out).strip())
# Clause candidates are numbered paragraphs starting close to the left content margin, not
# bare cross-references in the middle of text or equation numbers. All are navigation aids.
pat=re.compile(r'^(\d{1,2}(?:\.\d{1,3}){1,6}|[A-Z](?:\.\d{1,3}){1,6})(?=\s|$|[.:])')
legal=re.compile(r'^(\d{1,2})\.(?:\s|$)')
caption=re.compile(r'^(Table|Fig(?:ure)?\.?|Equation|Eq\.?)\s*(\d{1,2}\.(?:[A-Z]|\d{1,2})\.\d+(?:\.\d+)?)(?:\b|\s)',re.I)
clauses=[];caps=[];pages=[]
for i,p in enumerate(D):
 n=i+1;sec=page_section(n);t=raw[i];gp=None
 for line in t.splitlines()[:8]:
  if re.fullmatch(r'\s*\d{4}\s*',line):
   x=int(line)
   if 2583<=x<=5042:gp=x;break
 if gp is None:
  m=re.search(r'\(\s*(\d{4})\s*\)',t)
  gp=int(m.group(1)) if m and n==1 else None
 # use exact extracted text, with known legacy glyph problems flagged
 a=strip_header(t)
 # geometry and title extraction
 lines=[]
 for b in p.get_text('dict',flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
  for l in b.get('lines',[]):
   if not l.get('spans'):continue
   x,y,x2,y2=l['bbox'];st=''.join(s['text'] for s in l['spans']).strip()
   if st:lines.append((x,y,x2,y2,st,l['spans']))
 lines.sort(key=lambda z:(z[1],z[0]))
 seen=set()
 for j,(x,y,x2,y2,st,sp) in enumerate(lines):
  if y<65 or y>727:continue
  cm=caption.match(st)
  if cm:
   kind='Table' if cm[1].lower().startswith('table') else 'Figure' if cm[1].lower().startswith('fig') else 'Equation'
   ref=cm[2];key=(kind,ref)
   # Captions beginning a line are plausible destinations; duplicates remain candidates.
   if key not in seen:
    caps.append([kind,ref,n,round(y/p.rect.height,4),clean(st[:150])]);seen.add(key)
  m=pat.match(st)
  if not m and sec['part'] in [1,2] and sec['kind']=='chapter':m=legal.match(st)
  if not m or not 90<=x<=145:continue
  ref=m[1].rstrip('.')
  # require prefix to match chapter/appendix; allow previous section on shared page
  owner=sec
  prefix=ref.split('.')[0]
  if len(ref.split('.'))>1 and prefix!=sec['id']:
   k=bisect.bisect_right(starts,n)-2
   if k>=0 and sections[k]['id']==prefix and sec['p']==n and sections[k]['part']==sec['part']:owner=sections[k]
   else:continue
  if prefix.isdigit() and sec['kind']=='appendix' and '.' not in ref:continue
  # reject numbers in rows containing only decimal number (except exact heading having same row companion)
  tail=st[m.end():].strip(' .:-')
  if not tail:
   candidates=[z for z in lines[max(0,j-3):j+6] if z[0]>=x2-3 and abs(z[1]-y)<5 and z[4]!=st]
   if candidates:tail=' '.join(z[4] for z in candidates)
   else:
    candidates=[z for z in lines[j+1:j+10] if z[1]>y+3 and z[1]<y+23 and z[0]>=x-5 and not pat.match(z[4])]
    if candidates:tail=candidates[0][4]
  if not tail:continue
  if re.match(r'^(?:\d+(?:\.\d+)?\s*[,;]|[\d.,% ]+$)',tail):continue
  key=(owner['part'],ref,'clause')
  if key in seen:continue
  seen.add(key)
  title=clean(tail).replace('�','').strip()[:130]
  clauses.append([owner['part'],ref,n,round(y/p.rect.height,4),title])
 pages.append({'g':gp,'part':sec['part'],'id':sec['id'],'k':sec['kind'],'t':a})
 if n%400==0:print(n,len(clauses),len(caps),flush=True)
# Deduplicate headers with same exact context/ref, retain first and optional same-number candidates if different.
# Number collisions in later page notes are presented as candidates, rather than guessed.
groups=collections.defaultdict(list)
for c in clauses:
 key=str(c[0])+':'+c[1]
 groups[key].append(c)
# choose earliest plausible occurrence while retaining candidate pages for links; exact duplicates removed.
for key,items in groups.items():
 if len(items)>1:
  items.sort(key=lambda z:z[2])
# extract explicit reference tokens. JS uses same regex to link matching spans in displayed text.
# Keep values compact and source-backed.
data={'parts':[{'n':n,'title':t,'bn':bn} for n,t,bn in parts],'sections':sections,'pages':pages,'clauses':clauses,'captions':caps,'source':{'title':'Bangladesh National Building Code 2020','gazette':'Government gazette, 11 February 2021','count':len(D)}}
js=Path('assets/data/code.js')
js.write_text('window.BNBC='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';',encoding='utf-8')
print('TOTAL',len(pages),len(sections),len(clauses),len(groups),len(caps),js.stat().st_size)
print('TEST',[(x[0],x[1],x[2],x[4][:45]) for x in clauses if x[0]==6 and x[1] in ['2.5.4.2','8.1.7.1','6.3.3.3','10.1.1','13.1.2','K.5.1','6.4.7.3.5']])
