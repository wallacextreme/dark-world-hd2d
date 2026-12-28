import statistics as st,sys
for path in sys.argv[1:]:
 rows=[l.split() for l in open(path,encoding="utf-8-sig") if l.startswith("RESULT")]
 print(path,len(rows))
 for rank in 'EDCBAS':
  print(rank,end=' ')
  for i in range(4):
   seg=[l for l in rows if l[1]==rank and l[2]==str(i)]
   if seg: print('%dW %dact %dhp'%(sum(l[4]=='true' for l in seg),round(st.mean(int(l[5]) for l in seg)),round(st.mean(int(l[6]) for l in seg))),end=' | ')
  print()
