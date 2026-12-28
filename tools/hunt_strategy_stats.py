import sys,statistics as st,json,collections
for path in sys.argv[1:]:
 rows=[l.split(maxsplit=13) for l in open(path,encoding='utf-8-sig') if l.startswith('TACTIC ')]
 counts=collections.Counter()
 for r in rows:counts.update(json.loads(r[13]))
 print(path,len(rows),dict(counts))
 for rank in "EDCBAS":
  print(rank,end=" ")
  for mode in ('basico','elemental','berserker','defesa','trofeus','risco'):
   seg=[l for l in rows if l[1]==rank and l[2]==mode]
   if seg: print('%dW/%da/%dhp/%dmp/%db'%(sum(l[4]=='true' for l in seg),*[round(st.mean(int(l[i]) for l in seg)) for i in (5,6,10,11)]),end=" ")
  print()
