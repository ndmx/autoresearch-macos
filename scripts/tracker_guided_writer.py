"""Structured-event tracker, action planner and closed-grammar output guard.

This is deterministic support around a writer, not a learned tracker or an
arbitrary-natural-language verifier. Unsupported wording fails closed.
"""
import argparse,copy,json,re
from pathlib import Path

def require(ok,message):
 if not ok:raise ValueError(message)
def track(case):
 s=copy.deepcopy(case['initial'])
 for event in case['events']:
  op=event['op']
  if op=='consume':
   require(s['family']=='supply' and 0<event['amount']<=s['amount'],'Invalid consumption');s['amount']-=event['amount']
  elif op=='move_bag':
   require(s['family']=='location','No bag in this world');s['bag_room']=event['room']
   if s['inside_bag']:s['object_room']=event['room']
  elif op=='remove_tool':
   require(s['family']=='tools' and 0<event['amount']<=s['tools'],'Invalid removal');s['tools']-=event['amount']
  elif op=='finish_use':require(s['family']=='ownership' and event['actor']==s['holder'],'Wrong user')
  else:raise ValueError('Unknown event: '+op)
 return s

def execute(state,actions):
 s=copy.deepcopy(state)
 for a in actions:
  require(not goal_met(s),'Goal already completed')
  op=a['op'];actor=a['actor'];require(actor in [s['actor'],s['other']],'Unknown actor')
  if op=='refill':
   require(s['family']=='supply' and actor==s['actor'] and s['amount']==0,'Refill precondition');s['amount']=1
  elif op=='serve':
   require(s['family']=='supply' and actor==s['actor'] and a['recipient']==s['other'] and s['amount']>=1,'Serve precondition');s['amount']-=1;s['served_to']=a['recipient']
  elif op=='retrieve':
   require(s['family']=='location' and actor==s['actor'] and a['room']==s['object_room'],'Retrieve precondition');s['collected_by']=actor
  elif op=='return':
   require(s['family']=='ownership' and actor==s['holder'] and actor!=s['owner'] and a['recipient']==s['owner'],'Return precondition');s['holder']=s['owner']
  elif op=='store':
   require(s['family']=='ownership' and actor==s['owner']==s['holder'],'Store precondition');s['stored_by']=actor
  elif op=='fetch_tool':
   require(s['family']=='tools' and actor==s['actor'] and s['tools']==1,'Fetch precondition');s['tools']+=1
  elif op=='equip':
   require(s['family']=='tools' and actor==s['actor'] and a['recipient']==s['other'] and s['tools']>=2,'Equip precondition');s['tools']-=2;s['equipped']=[actor,s['other']]
  else:raise ValueError('Unknown action: '+op)
 return s

def goal_met(s):
 return {'supply':lambda:s.get('served_to')==s['other'],'location':lambda:s.get('collected_by')==s['actor'],'ownership':lambda:s.get('stored_by')==s['owner'],'tools':lambda:s.get('equipped')==[s['actor'],s['other']]}[s['family']]()

def plan(s):
 a=s['actor'];b=s['other'];f=s['family']
 if f=='supply':actions=([dict(op='refill',actor=a)] if s['amount']==0 else [])+[dict(op='serve',actor=a,recipient=b)]
 elif f=='location':actions=[dict(op='retrieve',actor=a,room=s['object_room'])]
 elif f=='ownership':actions=([dict(op='return',actor=s['holder'],recipient=s['owner'])] if s['holder']!=s['owner'] else [])+[dict(op='store',actor=s['owner'])]
 elif f=='tools':actions=([dict(op='fetch_tool',actor=a)] if s['tools']==1 else [])+[dict(op='equip',actor=a,recipient=b)]
 else:raise ValueError('Unsupported family')
 require(goal_met(execute(s,actions)),'Planner did not reach goal');return actions

def sentence(s,a):
 who=a['actor'];item=s['item'];op=a['op']
 if op=='refill':return f'{who} refills the jug with {item}.'
 if op=='serve':return f'{who} pours one cup of {item} for {a["recipient"]}.'
 if op=='retrieve':return f'{who} retrieves the {item} from the {a["room"]}.'
 if op=='return':return f'{who} returns the {item} to {a["recipient"]}.'
 if op=='store':return f'{who} puts away the {item}.'
 if op=='fetch_tool':return f'{who} fetches one more {item}.'
 if op=='equip':return f'{who} and {a["recipient"]} each take one {item} and begin together.'
 raise ValueError(op)

def candidate_actions(s):
 for actor in [s['actor'],s['other']]:
  for op in ['refill','store','fetch_tool']:yield dict(op=op,actor=actor)
  for recipient in [s['actor'],s['other']]:
   for op in ['serve','return','equip']:yield dict(op=op,actor=actor,recipient=recipient)
  for room in sorted(set(s.get('rooms',[]))):yield dict(op='retrieve',actor=actor,room=room)

def normalized(text):return re.sub(r'\s+',' ',text.strip()).casefold()
def validate_text(state,text):
 # Every sentence must parse; no substring acceptance, commentary or unknown verbs.
 candidates={normalized(sentence(state,a)):a for a in candidate_actions(state)}
 parts=re.findall(r'[^.]+\.',text.strip());require(normalized(' '.join(parts))==normalized(text),'Unparsed text')
 require(bool(parts),'Empty continuation');actions=[]
 for p in parts:require(normalized(p) in candidates,'Unsupported sentence grammar');actions.append(candidates[normalized(p)])
 final=execute(state,actions);require(goal_met(final),'Goal incomplete');return actions,final

def deliver(case,draft):
 state=track(case);actions=plan(state)
 try:parsed,final=validate_text(state,draft);return dict(text=draft,source='model',actions=parsed,final_state=final,fallback_reason=None)
 except ValueError as e:
  fallback=' '.join(sentence(state,a) for a in actions);parsed,final=validate_text(state,fallback)
  return dict(text=fallback,source='deterministic_fallback',actions=parsed,final_state=final,fallback_reason=str(e))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('case',type=Path);ap.add_argument('--draft',default='');args=ap.parse_args();case=json.loads(args.case.read_text());state=track(case);print(json.dumps(dict(state=state,plan=plan(state),result=deliver(case,args.draft)),indent=2))
if __name__=='__main__':main()
