import json
d=json.load(open('d.json'));p=json.load(open('p.json'))
out=[]
for line in open('picks'):
 h,g,c,*flag=line.strip().split('|')
 i,l,r=map(int,h.split()); k,(s,a,b)=p[i]; x,y=k.split()
 arms=[[d[w][j-1]] if j else [] for w,j in [(x,l),(y,r)]]
 print(len(out)+1,k,arms)
 out.append(dict(words=[x,y],root=a[-1],arms=arms,gloss=g,story=c,note=' '.join(flag)))
assert len(out)==len({tuple(o['words']) for o in out})==100
out[25]['arms'][0]=[['el lagarto','spanish']]
out[25]['note']='Spanish phrase supplied from Etymonline.'
out[0]['arms'][1].append(['camarade','middle french'])
out[1]['arms'][1].insert(0,['astrum','latin'])
out[1]['arms'][1].append(['desastre','middle french'])
out[2]['arms'][0].append(['tradicioun','middle english'])
out[2]['arms'][1].append(['tresoun','middle english'])
out[5]['arms'][0].append(['deske','middle english'])
out[5]['arms'][1].append(['dissh','middle english'])
out[6]['arms'][1].append(['champion','old french'])
out[7]['arms'][0].append(['ynche','middle english'])
out[7]['arms'][1].append(['ounce','middle english'])
out[11]['arms'][0].append(['naperoun','middle english'])
out[11]['arms'][1].append(['mapamonde','old french'])
out[15]['story']='A menu was a detailed list. A minute was the first small division of an hour.'
out[12]['story']='Fuel fed the hearth. The astronomer Kepler gave its name to a point where rays converge.'
out[41]['gloss']='king'
out[36]['weak']=1
out[3]['weak']=0
for o in out:
 for side,arm in enumerate(o['arms']):
  for node in arm:
   assert node in d[o['words'][side]] or node[0]=='el lagarto',node
def enrich(o,defs):
 assert len(defs)==sum(map(len,o['arms']))+2,(o['words'],defs)
 for arm in o['arms']:
  for j,node in enumerate(arm):arm[j]=node+[defs.pop(0)]
 o['meanings']=defs
for o,line in zip(out,open('meanings'),strict=True):enrich(o,line.strip().split('|'))
ext=json.load(open('expanded.json'))
for line in open('new'):
 h,g,c,*defs=line.strip().split('|')
 i,l,r=map(int,h.split());k,(s,a,b)=ext[i]
 o=dict(words=k.split(),arms=[[d[w][j-1]] if j else [] for w,j in zip(k.split(),[l,r])],root=a[-1],gloss=g,story=c,note='')
 enrich(o,defs);out.append(o)
out[100]['arms'][0].append(['cappuccino','italian','Capuchin friar'])
out[100]['arms'][1].append(['escaper','old northern french','get away'])
out[100].update(weak=0,note='The colour comparison is a likely explanation for the drink’s name.')
out[101]['arms'][1].append(['crētāceus','latin','chalk-like'])
out[101]['arms'][0].insert(0,['craie','french','chalk'])
out[101]['words'][1]='Cretaceous'
out[102]['arms'][1].append(['zero','italian','zero'])
out[108]['story']='The Sanskrit word could mean gravel or sugar. The adjective saccharine still suggests a little too much sweetness.'
out[126]['root']=['papȳrus','latin']
out[126]['arms']=[[['paper','anglo-norman','writing paper']],[['papirus','middle english','papyrus plant']]]
out[126]['gloss']='papyrus, writing material'
out[118]['words'][0]='étude'
out[123]['words'][0]='crêpe'
out[67]['meanings'][1]='load or demand payment'
out[67]['story']='Carry meant transporting something by cart. Charge meant loading the cart. Later, a cost could be a load to bear.'
out[33]['arms'][0].insert(0,['colonnello','italian','commander of a column'])
out[84]['arms'][0].append(['senior','latin','older'])
out[84]['arms'][0]=[]
assert len(out)==len(set(tuple(o['words']) for o in out))==130
open('reconstructed.json','w').write(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
