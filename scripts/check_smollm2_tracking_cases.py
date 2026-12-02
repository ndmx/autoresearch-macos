"""Independently execute the frozen probe's limited event grammar to check labels."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def check(case):
    sentences=case['story'].split('. ')
    a,b,c,room=re.fullmatch(r'(\w+), (\w+), and (\w+) are in the (\w+)',sentences[0]).groups()
    locations={p:room for p in (a,b,c)}
    actor,obj,other=re.fullmatch(r'(\w+) is carrying the (\w+) and the (\w+)',sentences[1]).groups()
    holders={obj:actor,other:actor};ground={}
    for event in sentences[2:]:
        event=event.rstrip('.')
        if m:=re.fullmatch(r'(\w+) (?:walks to|returns to|walks back to) the (\w+)',event):
            who,dest=m.groups();locations[who]=dest
        elif m:=re.fullmatch(r'(\w+) puts the (\w+) down in the (\w+)',event):
            who,item,dest=m.groups();assert holders[item]==who and locations[who]==dest
            holders[item]=None;ground[item]=dest
        elif m:=re.fullmatch(r'(\w+) hands the (\w+) to (\w+)',event):
            who,item,recipient=m.groups();assert holders[item]==who and locations[who]==locations[recipient]
            holders[item]=recipient
        elif m:=re.fullmatch(r'(\w+) picks up the (\w+)',event):
            who,item=m.groups();assert holders[item] is None and ground[item]==locations[who]
            holders[item]=who
        elif m:=re.fullmatch(r'(\w+) leaves the (\w+) where it is',event):
            who,item=m.groups();assert holders[item] is None and ground[item]==locations[who]
        else:raise AssertionError(event)
    holder=holders[case['object']];room=locations[holder] if holder else ground[case['object']]
    assert (room,holder or 'nobody')==(case['expected_location'],case['expected_holder']),case['id']
if __name__=='__main__':
    data=json.loads((ROOT/'docs/records/smollm2-tracking-cases.json').read_text())
    for c in data['cases']:check(c)
    for pair in {c['pair'] for c in data['cases']}:
        members=[c for c in data['cases'] if c['pair']==pair]
        assert len(members)==2 and members[0]['expected']!=members[1]['expected']
    print('16 legal event sequences and labels verified; all 8 paired answers must differ.')
