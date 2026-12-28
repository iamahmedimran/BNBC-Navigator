from PIL import Image
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
files=sorted(Path('assets/pages').glob('*.png'))
def convert(f):
 w=f.with_suffix('.webp');im=Image.open(f).convert('RGB');im.save(w,'WEBP',lossless=True,method=3);return w.stat().st_size
if __name__=='__main__':
 total=0
 with ProcessPoolExecutor(max_workers=7) as ex:
  for i,sz in enumerate(ex.map(convert,files),1):
   total+=sz
   if i%400==0 or i==len(files):print(i,round(total/1024/1024,1),flush=True)
