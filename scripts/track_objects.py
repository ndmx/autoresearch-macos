"""Track one to four objects using frozen shared rules and explicit routing."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import torch
from drop_tracker import DropTracker
from multi_object_tracker import rollout,validate_schema


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checkpoint',type=Path,required=True);p.add_argument('--story',type=Path,required=True)
    p.add_argument('--people',nargs=2,default=['Maya','Leo']);p.add_argument('--objects',nargs='+',required=True)
    p.add_argument('--rooms',nargs=3,default=['kitchen','garden','hall']);a=p.parse_args()
    validate_schema(a.people,a.objects,a.rooms);torch.set_num_threads(1)
    saved=torch.load(a.checkpoint,map_location='cpu',weights_only=True)
    if saved.get('feature_count')!=15:raise ValueError('Requires a verified drop-tracker checkpoint')
    model=DropTracker(**saved['model_config']);model.load_state_dict(saved['model_state_dict']);model.requires_grad_(False)
    row=dict(id='user',people=a.people,objects=a.objects,rooms=a.rooms,story=a.story.read_text().strip())
    history=rollout(model,[row])['user']
    print(json.dumps(dict(kind='learned_local_predictions_with_explicit_object_routing',scope='Legal canonical stories; two people, one to four objects, three rooms',columns=a.people+a.objects,history=history,answers=history[-1]['answers']),indent=2))

if __name__=='__main__':main()
