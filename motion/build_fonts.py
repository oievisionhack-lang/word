"""timeline.json の文言に必要なフォント分割だけを取り出す。引数: npm展開先"""
import json,re,shutil,sys,pathlib
src=pathlib.Path(sys.argv[1]); here=pathlib.Path(__file__).parent; look=json.load(open(here/'look.json'))
need={ord(c) for c in (here/'timeline.json').read_text()+'0123456789　 '}
css=[]; got=set()
for pkg,ws in ((look['font'].lower().replace(' ','-'),(500,700,900)),('jetbrains-mono',(500,))):
  for w in ws:
    t=(src/pkg/'package'/f'{w}.css').read_text()
    for blk in re.findall(r'@font-face\s*\{.*?\}',t,re.S):
      if 'font-style: normal' not in blk: continue
      m=re.search(r'unicode-range:\s*([^;]+);',blk); hit=set()
      if m:
        for r in m[1].split(','):
          a,*b=r.strip()[2:].split('-'); lo,hi=(int(a.replace('?','0'),16),int(a.replace('?','F'),16)) if '?' in a else (int(a,16),int(b[0] if b else a,16)); hit|={c for c in need if lo<=c<=hi}
        if not hit: continue
      f=re.search(r'url\(\.?/?files/([^)]+\.woff2)\)',blk)[1]; shutil.copy(src/pkg/'package/files'/f,here/'fonts'/f)
      css.append(re.sub(r'src:[^;]+;',f'src: url({f}) format("woff2");',blk)); got|=hit
  lic=src/pkg/'package/LICENSE'
  if lic.exists(): shutil.copy(lic,here/'fonts'/f'LICENSE-{pkg}.txt')
(here/'fonts/fonts.css').write_text('\n'.join(css)); print(len(css),'分割 / 不足文字:',''.join(chr(c) for c in need-got if c>126))
