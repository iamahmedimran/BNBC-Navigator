from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image
import fitz,os
PDF=Path('input/Bangladesh-National-Building-Code-2020-compressed.pdf').resolve()
OUT=Path('assets/pages').resolve()
def render_chunk(chunk):
 d=fitz.open(PDF)
 count=total=0
 for i in chunk:
  p=d[i]
  # Keep the official printed page layout intact, including tables and equations.
  w=1080; mat=fitz.Matrix(w/p.rect.width,w/p.rect.width)
  pix=p.get_pixmap(matrix=mat,alpha=False)
  im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
  f=OUT/f'{i+1:04d}.png'
  im.quantize(colors=48,dither=Image.Dither.NONE).save(f,'PNG',compress_level=5)
  total+=f.stat().st_size;count+=1
 return count,total
if __name__=='__main__':
 OUT.mkdir(parents=True,exist_ok=True)
 d=fitz.open(PDF);n=len(d);d.close()
 chunks=[list(range(i,min(i+24,n))) for i in range(0,n,24)]
 c=t=0
 with ProcessPoolExecutor(max_workers=7) as ex:
  for nn,ss in ex.map(render_chunk,chunks):
   c+=nn;t+=ss
   if c%240==0 or c==n:print(c,round(t/1024/1024,1),'MiB',flush=True)
