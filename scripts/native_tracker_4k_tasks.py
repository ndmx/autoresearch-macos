"""Fresh controlled tracker-interface cases, separate from v1 evaluation."""
import random
from model_tools import World,Event

def build():
 rng=random.Random(929005);rows=[]
 for i in range(20):
  p,q=rng.sample(['Zara','Milo','Tessa','Bruno','Esme','Niko'],2)
  a,b,c=rng.sample(['studio','attic','cellar','lounge','garage'],3)
  x,y=rng.sample(['scarf','mug','token','brush','wallet'],2)
  events=[('move',p,a),('move',q,c),('place',x,a),('place',y,c),('pick_up',p,x),('move',p,b)]
  expected=b
  if i%4==0:events += [('drop',p,x),('move',p,c)]
  elif i%4==1:events += [('move',p,c)];expected=c
  elif i%4==2:events += [('drop',p,x),('move',q,b),('pick_up',q,x),('move',q,a)];expected=a
  else:events += [('pick_up',q,y),('move',q,a)]
  w=World((p,q),(a,b,c),(x,y));story=[w.apply(Event(*e)) for e in events];assert w.location(x)==expected
  rows.append(dict(id=f'native-tracker-4k-{i:02}',category='tracking',expected=expected,people=[p,q],rooms=[a,b,c],objects=[x,y],sentences=story,question_object=x,events=[dict(action=u,subject=v,target=z) for u,v,z in events],prompt=f'People: {p}, {q}. Rooms: {a}, {b}, {c}. Objects: {x}, {y}. '+ ' '.join(story)+f' Where is the {x}? Return its room name as your answer string.'))
 assert len({r['prompt'] for r in rows})==20
 return rows
