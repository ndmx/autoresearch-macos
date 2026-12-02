"""Freeze fresh instances without touching prior cases or final test."""
import json
from pathlib import Path
from tracker_guided_writer import track,plan,execute,goal_met
ROOT=Path(__file__).resolve().parents[1]
def main():
 source=ROOT/'docs/records/larger-writer-data.json'
 text=source.read_text()
 for old,new in [('Talia','Nadia'),('Marco','Owen'),('Hana','Petra'),('Luis','Felix'),('pear juice','apple juice'),('lemonade','grape juice'),('compass','notebook'),('lantern','scarf'),('camera','guitar'),('flask','mug'),('hammers','spoons'),('hammer','spoon'),('brushes','rakes'),('brush','rake'),('study','bedroom'),('garage','patio')]:text=text.replace(old,new)
 data=json.loads(text)
 for case in data['cases']:
  assert track(case)==case['verified_state'] and plan(track(case))==case['verified_plan']
  assert goal_met(execute(track(case),plan(track(case))))
 p=ROOT/'docs/records/critic-writer-data.json';assert not p.exists();p.write_text(json.dumps(data,indent=2)+'\n')
 print('16 cases frozen; all symbolic plans valid')
if __name__=='__main__':main()
