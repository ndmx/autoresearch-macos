"""Fixed trajectories with a broader authored language curriculum."""
import copy
import random
from collections import Counter
import curated_tracking as ct
from run_support import config_digest

TRAIN={
 'move':ct.TEMPLATES['move'][:3]+[
  '{s} went to the {t}.','To the {t}, {s} goes.','{s} is now in the {t}.',
  'After moving, {s} is in the {t}.','{s} arrives in the {t}.','{s} walks over to the {t}.',
  'Now {s} goes into the {t}.','{s} moved into the {t}.','Into the {t} goes {s}.'],
 'place':ct.TEMPLATES['place'][:3]+[
  'A {s} lies in the {t}.','In the {t}, there is a {s}.','The {t} contains the {s}.',
  'We see the {s} in the {t}.','A {s} is located in the {t}.','The {s} sits in the {t}.',
  'Here is a {s}, in the {t}.','Inside the {t} is a {s}.','The {s} lies inside the {t}.'],
 'pick_up':ct.TEMPLATES['pick_up'][:3]+[
  '{s} took the {t}.','The {t} was taken by {s}.','{s} picked up the {t}.',
  '{s} has just taken the {t}.','Now {s} collects the {t}.','The {t} is taken by {s}.',
  '{s} takes hold of the {t}.','{s} starts carrying the {t}.','{s} now holds the {t}.']}
SYNTAX={
 'move':['The room that {s} goes to is the {t}.','It is the {t} that {s} walks into.'],
 'place':['The room containing the {s} is the {t}.','It is in the {t} that the {s} lies.'],
 'pick_up':['The person taking the {t} is {s}.','It is {s} who collects the {t}.']}
LEXICAL={
 'move':['{s} travels to the {t}.','{s} proceeds to the {t}.'],
 'place':['The {s} rests in the {t}.','The {s} is situated in the {t}.'],
 'pick_up':['{s} lifts the {t}.','{s} retrieves the {t}.']}
BOTH={
 'move':['The room that {s} travels to is the {t}.','It is the {t} that {s} proceeds to.'],
 'place':['The room where the {s} rests is the {t}.','It is in the {t} that the {s} is situated.'],
 'pick_up':['The person lifting the {t} is {s}.','It is {s} who retrieves the {t}.']}


def render(rows,templates,seed,category=None):
 rng=random.Random(seed);out=[];pair_choices={}
 for original in rows:
  r=copy.deepcopy(original)
  choices=pair_choices.setdefault(r['pair_id'],[rng.randrange(len(templates[e['action']])) for e in r['events']])
  r['language_source_id']=r['id'];r['template_ids']=choices.copy()
  r['story']='\n'.join(templates[e['action']][i].format(s=e['subject'],t=e['target']) for e,i in zip(r['events'],choices))
  r['id']=config_digest({'source':r['language_source_id'],'story':r['story']})
  if category:r['category']=category;r['pair_id']='fresh:'+r['pair_id']
  out.append(r)
 return out


def build():
 old=ct.build();training=render(old['train'],TRAIN,20260928)
 # New underlying development stories; all previous training/dev trajectories excluded.
 fresh=ct.build(seed=20261001)['dev']
 used={r['trajectory'] for group in old.values() for r in group}
 if any(r['trajectory'] in used for r in fresh):raise ValueError('Fresh evaluation trajectory overlap')
 dev=[]
 for i,(source,category,templates) in enumerate([
  ('familiar','familiar',TRAIN),('wording','syntax',SYNTAX),('order','lexical',LEXICAL),
  ('both','both_new',BOTH),('long','long',TRAIN)]):
  group=[r for r in fresh if r['category']==source]
  dev.extend(render(group,templates,20260929+i,category))
 # Previously inspected holdouts remain explicitly diagnostic, never primary.
 for r in old['dev']:
  r=copy.deepcopy(r);r['category']='old_'+r['category'];dev.append(r)
 return dict(train=training,dev=dev)


def observations(rows):
 """Primary inference inputs are derived solely from visible observations/schema."""
 return [dict(id=r['id']+':'+str(i),prompt=ct.event_prompt(r,text))
         for r in rows for i,text in enumerate(r['story'].splitlines())]


def audit(pack):
 old=ct.build();training=pack['train'];dev=pack['dev']
 if len(training)!=len(old['train']):raise ValueError('Changed training count')
 for a,b in zip(training,old['train']):
  for key in ('events','canonical','states','answer','trajectory','names','rooms','pair_id'):
   if a[key]!=b[key]:raise ValueError('Changed training trajectory: '+key)
 if set(x for a in TRAIN.values() for x in a)&set(x for d in (SYNTAX,LEXICAL,BOTH) for a in d.values() for x in a):raise ValueError('Template leakage')
 for r in training+dev:
  replay=ct.materialize([ct.Event(**e) for e in r['events']],r['names'][:2],r['names'][2])
  if any(replay[k]!=r[k] for k in replay):raise ValueError('Simulator replay differs')
 if len({r['id'] for r in training+dev})!=len(training+dev):raise ValueError('Duplicate rows')
 if {r['trajectory'] for r in training}&{r['trajectory'] for r in dev}:raise ValueError('Trajectory leakage')
 ct.score(training,{r['id']:r['answer'] for r in training});ct.score(dev,{r['id']:r['answer'] for r in dev})
 known={i['prompt'] for i in observations(training)};groups={}
 for cat in sorted({r['category'] for r in dev}):
  rows=[r for r in dev if r['category']==cat];items=observations(rows)
  groups[cat]=dict(stories=len(rows),events=len(items),training_seen_prompts=sum(i['prompt'] in known for i in items))
 for cat in ('syntax','lexical','both_new'):
  if groups[cat]['training_seen_prompts']:raise ValueError('Held-out language appeared in training')
 counts={a:Counter() for a in TRAIN}
 for r in training:
  for e,i in zip(r['events'],r['template_ids']):counts[e['action']][i]+=1
 if any(len(counts[a])!=len(TRAIN[a]) for a in TRAIN):raise ValueError('Training phrase not represented')
 return dict(training_stories=len(training),training_events=sum(len(r['events']) for r in training),
             training_template_counts={a:dict(c) for a,c in counts.items()},development=groups,
             limitations='Authored finite grammar; familiar entities. Lexical and combined groups also use held-out setup orders. No arbitrary-language claim.')
