import duckdb,json,collections,itertools,re
from wordfreq import zipf_frequency as z
from rapidfuzz.fuzz import ratio
g=collections.defaultdict(set)
for a,b,c,d in duckdb.sql("""select distinct term1,lang1,term2,lang2 from 'e.parquet' where relationship_type in ('derived','borrowed','inherited') and lang1 in ('english','latin','old french','middle english','ancient greek','french','italian','old english','spanish','old norse','proto-germanic','proto-west germanic','arabic','dutch','german')""").fetchall():
 if c and len(c)>1 and not c.startswith('-') and a:g[a,b].add((c,d))
f={a:z(a,'en') for a,b in g if b=='english' and re.fullmatch('[a-z]{3,}',a)}
r=collections.defaultdict(dict)
for w in sorted(f):
 if f[w]<2.45:continue
 a=w,'english'
 for b in sorted(g[a]):
  if b[1]!='english':r[b][w]=[b]
 for b in sorted(g[a]):
  if b[1]=='english':continue
  for c in sorted(g.get(b,[])):
   if c[1]!='english':r[c].setdefault(w,[b,c])
pairs={}
for c,v in r.items():
 if len(v)>60:continue
 for a,b in itertools.combinations(v,2):
  if ratio(a,b)>72 or a in b or b in a or set(v[a][:-1])&set(v[b][:-1]):continue
  score=sum(min(f[x],4.8) for x in (a,b)) - ratio(a,b)/35 - .55*(len(v[a])+len(v[b])-2)
  k=a+' '+b
  if k not in pairs or score>pairs[k][0]:pairs[k]=[round(score,4),v[a],v[b]]
p=sorted(pairs.items(),key=lambda x:-x[1][0])
json.dump(p,open('expanded.json','w'))
print(len(p))
