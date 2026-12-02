"""Run learned drop tracking on a legal story in the documented canonical format."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import torch
from drop_tracker import DropTracker,rollout


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checkpoint',type=Path,required=True)
    p.add_argument('--story',type=Path,required=True)
    p.add_argument('--people',nargs=2,default=['Maya','Leo'])
    p.add_argument('--object',default='key');p.add_argument('--rooms',nargs=3,default=['kitchen','garden','hall'])
    a=p.parse_args();names=sorted(a.people)+[a.object]
    if len(set(names+a.rooms+['unknown']))!=7:raise ValueError('Names/rooms must be distinct and cannot be unknown')
    story=a.story.read_text().strip()
    if not story:raise ValueError('Story cannot be empty')
    torch.set_num_threads(1);saved=torch.load(a.checkpoint,map_location='cpu',weights_only=True)
    if saved.get('feature_count')!=15:raise ValueError('Requires a drop-tracker checkpoint')
    model=DropTracker(**saved['model_config']);model.load_state_dict(saved['model_state_dict']);model.requires_grad_(False)
    history=rollout(model,[dict(id='user',names=names,rooms=a.rooms,story=story)])['user']
    print(json.dumps(dict(kind='learned_model_predictions',scope='Legal canonical stories only; no semantic legality validation',columns=names,history=history,answer=history[-1]['answer']),indent=2))

if __name__=='__main__':main()
