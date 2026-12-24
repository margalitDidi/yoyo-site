#!/usr/bin/env python3
"""apply.py CUR_MAIN_INDEX PREPARED_INDEX OUT_INDEX
Takes the code (CSS/JS/translations) from the prepared file and the CURRENT site data from main,
then applies the end-of-2026 sale data edits on top. Safe to re-run (idempotent)."""
import re,json,sys,time
cur,prep,out=[open(x,encoding='utf-8').read() if i<2 else x for i,x in enumerate(sys.argv[1:4])]
rx=re.compile(r'(<script id="data"[^>]*>)(.*?)(</script>)',re.S)
Sc=json.loads(rx.search(cur).group(2));Sp=json.loads(rx.search(prep).group(2))
# 1. sale deal + section titles
Sc['deals']=Sp['deals']
for k in('deals_title','deals_sub'):Sc['texts'][k]=Sp['texts'][k]
# 2. shipping time 5 -> 9 business days (only if still the old wording)
SH=[('המשלוח אורך עד 5 ימי עסקים.','המשלוח אורך עד 9 ימי עסקים, עקב עומס בחברת השילוח.'),('המשלוח עצמו אורך עד 5 ימי עסקים.','המשלוח עצמו אורך עד 9 ימי עסקים, עקב עומס בחברת השילוח.')]
for k,v in list(Sc['texts'].items()):
    if isinstance(v,str):
        for a,b in SH:v=v.replace(a,b)
        Sc['texts'][k]=v
# 3. prices
NEW={'קרואסון':14,'דונאט קלאסי':14,'לימון':15,'לוטוס':16,'ביצת קינדר':17}
for p in Sc['products']:
    t=p.get('title','').strip()
    for name,price in NEW.items():
        if t=='תבנית סיליקון '+name:p['price']='₪%d'%price
now=int(time.time()*1000);Sc['savedAt']=now;Sc['updatedAt']=now
res=prep[:rx.search(prep).start(2)]+json.dumps(Sc,ensure_ascii=False,separators=(',',':'))+prep[rx.search(prep).end(2):]
open(out,'w',encoding='utf-8').write(res);print('written',out,len(res))
