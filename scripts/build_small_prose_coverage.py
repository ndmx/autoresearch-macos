"""Broader reviewed continuations with explicit coverage and fresh held-out checks."""
import json,random,hashlib
from pathlib import Path
from build_small_prose_repair import TEMPLATES
from build_small_sft import tracking,instruction,STORY_SYSTEM
from build_smollm2_stress import make,names
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
NEW=[
('missing_key','{a} wanted to unlock a shed. The key was in a drawer inside the house.','{a} went into the house and took the key from the drawer. Back at the shed, {a} used it to unlock the door.'),
('locked_shed','{a} wanted a rake from a locked shed. {b} had the only shed key.','{a} asked {b} to unlock the shed. {b} brought the key and opened the door, so {a} could take out the rake.'),
('heavy_box','{a} tried to carry a heavy box alone. {b} was standing nearby.','{a} set the box down and asked {b} for help. They each held one side and carried the box together.'),
('fragile_tower','{a} built a tower of blocks on a tray. {b} wanted to move the tray through a low doorway.','They checked the height and saw that the tower would hit the frame. {a} removed the top blocks, and {b} carried the shorter tower through before they rebuilt it.'),
('reserved_seeds','{a} saved a packet of seeds for planting next week. {b} asked to use some in a craft project.','{a} explained that these seeds were needed for the garden. They found some beads for the craft instead and left the seed packet unopened.'),
('different_lunches','{a} packed a cheese sandwich in a blue bag and fruit in a yellow bag. {b} asked for the fruit.','{a} handed {b} the yellow bag with the fruit. The cheese sandwich stayed in the blue bag.'),
('borrowed_umbrella','{a} borrowed an umbrella from {b} during a shower. By evening the rain had stopped.','{a} let the umbrella dry, folded it, and returned it to {b}. {a} thanked {b} for lending it.'),
('seat_saved','{a} kept an empty chair for {b}, who was bringing the drinks. Another guest asked to sit there.','{a} explained that the chair was saved for {b} and fetched another chair for the guest. When {b} returned, everyone had a seat.'),
('oven_timer','{a} put bread in the oven and set a timer. The timer rang while {a} was reading.','{a} put the book down and checked the bread. It was ready, so {a} used oven gloves to take it out and turned off the oven.'),
('wrong_bus','{a} wanted the bus to the park. A bus marked Museum stopped first.','{a} checked the sign and stayed at the stop. When the bus marked Park arrived, {a} got on that bus.'),
('empty_glue','{a} was making a paper crown. The glue bottle was empty, but a roll of tape was on the desk.','{a} used a small piece of tape to join the ends of the crown. With the paper held together, {a} put the finished crown on.'),
('needs_stool','{a} needed a mixing bowl from a high shelf. A sturdy step stool stood beside the cupboard.','{a} placed the stool firmly beside the cupboard and climbed up carefully. After taking the bowl down, {a} returned the stool to its place.'),
('short_rope','{a} wanted to tie a bundle with a short rope. The rope did not reach around the bundle.','{a} untied the short rope and found a longer one in the drawer. The longer rope fitted around the bundle, so {a} tied it securely.'),
('fallen_hat','{a} hung a hat on a peg. Later, {b} knocked it onto the bench while moving a coat.','{a} looked at the peg and saw that the hat was missing. {b} pointed to the bench, and {a} picked up the hat from there.'),
('returned_pail','{a} left an empty pail beside the tap. {b} filled it and carried it to the flower bed.','When {a} needed the pail, {b} explained where it was. {a} found it beside the flower bed and used the water to finish watering the flowers.'),
('changing_owner','{a} gave a notebook to {b} as a present. The next day, {a} wanted to read a page in it.','{a} asked {b} for permission to look at the notebook. {b} lent it over, and {a} returned it after reading the page.'),
('one_pair_scissors','{a} was cutting paper with the only pair of scissors. {b} needed to cut a ribbon.','{b} waited while {a} finished cutting the paper. Then {a} handed over the scissors, and {b} cut the ribbon.'),
('two_deliveries','{a} had a letter for {b} and a parcel for the baker. The bakery was the first stop.','{a} handed the parcel to the baker and kept the letter. Then {a} went to find {b} and delivered the letter.'),
('spilled_flour','{a} measured flour for a cake. Half of it spilled before it reached the mixing bowl.','{a} cleaned up the spilled flour and measured enough fresh flour to replace it. Then {a} added the correct amount to the bowl and continued the recipe.'),
('too_hot_drink','{a} made a cup of tea for {b}. Steam rose from the cup, and it was too hot to drink.','{b} set the cup down and waited for it to cool. After testing a small sip, {b} drank the tea comfortably.'),
('frozen_path','{a} planned to push a cart along a path covered in ice. A clear path led around the other side of the garden.','{a} took the clear path instead of pushing the cart across the ice. The route was longer, but the cart reached the shed safely.'),
('tangled_yarn','{a} was knitting a scarf. The yarn caught around the leg of a chair.','{a} stopped pulling and unwound the yarn from the chair leg. With the yarn free, {a} continued knitting the scarf.'),
('broken_bucket','{a} filled a bucket to wash a bench. Water leaked through a crack in the bucket.','{a} poured the remaining water into an unbroken bucket. Then {a} used that water to wash the bench and set the cracked bucket aside.'),
('map_wet','{a} needed a paper map for a walk. Some water splashed onto one corner of it.','{a} gently blotted the wet corner and laid the map flat to dry. Once the route was readable and the paper dry, {a} packed the map for the walk.'),
('pet_food','{a} put a cat\'s dinner in a bowl on a high counter. The cat waited on the floor.','{a} moved the bowl from the counter to the cat\'s feeding mat. The cat could reach it there and began to eat.'),
('train_time','{a} had a ticket for a train leaving at three. It was half past two, and the station was ten minutes away.','{a} put the ticket safely in a pocket and left for the station. Arriving before three, {a} found the platform and boarded the correct train.'),
('mismatched_shoes','{a} found a red shoe by the door and a blue shoe beneath a chair. The other red shoe was in the cupboard.','{a} took the red shoe from the cupboard and paired it with the red shoe by the door. The blue shoe stayed beneath the chair.'),
('one_slice','{a} and {b} wanted to share the last slice of bread. A knife and a clean plate were on the table.','{a} put the slice on the plate and cut it into two pieces. Each person took one piece, so they shared the single slice.'),
('packed_lantern','{a} packed a lantern for a camping trip. Before leaving, {b} noticed that it had no batteries.','{a} found the correct batteries and put them into the lantern. After checking that it lit up, {a} switched it off and packed it again.'),
('forgotten_message','{a} promised to tell {b} that the meeting had moved to the library. {b} was about to leave for the old meeting place.','{a} called to {b} and explained the change before {b} left. With the new address clear, {b} went to the library.'),
('torn_envelope','{a} had written a letter to {b}. The envelope tore while {a} was sealing it.','{a} took the letter out and placed it in a fresh envelope. After writing the address and sealing it, {a} posted the letter to {b}.'),
('plants_in_shade','{a} put a tray of seedlings beneath a table while cleaning. The seedlings needed sunlight during the day.','After cleaning, {a} moved the tray from beneath the table to the sunny windowsill. The seedlings had light again, and the empty space below the table stayed clear.')]
TESTS=[
('A musician carried a violin in a closed case. A gust blew the sheet music off a stand while the musician was opening the front door.','Secure or recover the music without losing or duplicating violin/case.'),
('A child had promised to return a borrowed magnifying glass after lunch. Lunch was over, and a beetle outside looked interesting.','Handle return obligation explicitly.'),
('Two cousins wanted to paint separate posters. They had plenty of paint but only one brush.','Coordinate the single brush or explicitly obtain another.'),
('A shopkeeper placed a silver bracelet in a small box. An assistant moved the closed box from the counter to a drawer.','Bracelet stays with box unless explicitly removed.'),
('A gardener carried a full watering can toward a narrow passage. A stack of empty pots blocked the passage.','Resolve obstacle while preserving water and can.'),
('A baker needed six eggs for a recipe but found only four in the carton.','Address shortage before claiming to follow six-egg recipe.'),
('A rabbit collected dry leaves for a nest. A sudden gust scattered the leaves across the path.','Recover or replace leaves before claiming nest finished.'),
('A girl wrapped a blue marble for her brother and kept a green marble for herself. Her brother arrived to collect his present.','Keep the marble recipients/colors consistent.'),
('A boy left a kite on a dry porch. His aunt carried it into the garage when the weather changed.','Find kite in garage or explicitly explain another move.'),
('A woman needed to take a tall cake to a party. The lid of her carrying box pressed against the icing.','Address inadequate clearance without pretending existing lid fits.'),
('A child was pouring juice into three cups. The jug ran empty after the second cup.','Resolve third cup shortage explicitly.'),
('A clockmaker put a tiny spring in a shallow dish. A visitor needed the dish and asked before picking it up.','Protect spring when responding to request.'),
('A boy was carrying a sleeping kitten upstairs. A toy lay on the next step.','Handle obstacle without dropping kitten.'),
('Two children saved a seat on a boat for their grandfather. The boat was ready to leave, but he had not arrived.','Address waiting or departure decision and saved seat.'),
('A farmer put a basket of eggs in a cart. The wheel hit a stone, and one egg cracked.','Do not pretend all eggs remain intact; handle crack plausibly.'),
('A woman left her reading glasses beside a sewing basket. Her son moved the basket but left the glasses where they were.','Glasses do not move with basket.'),
('A child had a ticket for the afternoon puppet show. At the entrance, the attendant asked to see it.','Present existing ticket or explicitly retrieve it.'),
('A duck wanted to carry a ribbon across a pond. The ribbon needed to stay dry for a celebration.','Address water exposure before claiming ribbon dry.'),
('A girl had nearly finished a paper mobile. The last shape needed a hole, but the hole punch was in another room.','Retrieve tool or explain suitable alternative.'),
('A boy put clean towels on a chair. The chair was needed for a guest who had just arrived.','Move towels before seating guest or choose other seat.'),
('A woman had promised a neighbor some cherries. She found that a few in her bowl were bruised.','Sort/replace/communicate condition rather than ignore it.'),
('A child placed two shells in a red pouch and a pebble in a blue pouch. A friend asked to see the pebble.','Pebble is in blue pouch unless moved.'),
('A man was setting up a telescope outside. Clouds covered the sky before he finished.','Respect visibility constraint instead of clear observations through clouds.'),
('A child planned to decorate a card with three stars. Two stars were cut out, and there was enough paper for one more.','Make third star or explicitly change plan; preserve count.')]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 from transformers import AutoTokenizer
 out=REC/'small-prose-coverage-data.json';assert not out.exists()
 oldpath=REC/'small-prose-repair-data.json';old=json.loads(oldpath.read_text());rng=random.Random(420109);people=['Ada','Finn','Iris','Noel','Rosa','Theo','Uma','Will','Zara','Owen','June','Max','Cora','Eli','Nia','Hugo','Alma','Ben','Cleo','Dara','Enzo','Faye','Gus','Hana','Ivan','Jade','Kira','Liam','Milo','Nora','Opal','Pia'];narrative=[]
 for kind,prompt,target in TEMPLATES+NEW:
  for i,a in enumerate(rng.sample(people,12)):
   b=rng.choice([x for x in people if x!=a]);narrative.append(dict(id=f'coverage-{kind}-{i}',kind='story',category='reviewed_short_prose',template=kind,system=STORY_SYSTEM,prompt=prompt.format(a=a,b=b),answer=target.format(a=a,b=b)))
 assert len(narrative)==768 and len({r['prompt'] for r in narrative})==768
 groups=dict(old['groups']);groups['story']=narrative+[r for r in old['groups']['story'] if r['category']=='checked_state_summary'];assert len(groups['story'])==1024
 test=tracking(430109,8)+instruction(440109,32);rng=random.Random(450109)
 for i in range(8):
  n=names(rng);a,b,c,obj,other,s,e,t=n;events=[('drop',a,obj),('drop',a,other),('pickup',b,obj),('pickup',b,other),('move',b,e),('drop',b,obj if i%2==0 else other),('move',b,t),('move',c,e)]
  case=make(f'coverage-composition-{i}','interleaved',n,events,False);test += [dict(r,kind='composition',slot=0 if r['primary'] else 1,story_id=case['group']) for r in case['rows']]
 stories=[dict(id=f'coverage-story-{i}',kind='story_generation',category='fresh',system=STORY_SYSTEM,prompt=p,review_constraint=c) for i,(p,c) in enumerate(TESTS)]
 trainprompts={r['prompt'] for rows in groups.values() for r in rows};heldout={r['prompt'] for r in test+stories};assert not trainprompts&heldout
 for source in [old,json.loads((REC/'small-sft-data.json').read_text())]:assert not {r['prompt'] for r in source['test']+source['story_tests']+source['development']}&heldout
 tok=AutoTokenizer.from_pretrained(ROOT/'data/smollm2-360m-instruct-v1',local_files_only=True);sizes=[]
 for rows in groups.values():
  for r in rows:
   prefix=tok.apply_chat_template([dict(role='system',content=r['system']),dict(role='user',content=r['prompt'])],tokenize=True,add_generation_prompt=True);sizes.append(len(prefix)+len(tok.encode(r['answer'],add_special_tokens=False))+1)
 assert max(sizes)<=256
 data=dict(groups=groups,development=old['development'],test=test,story_tests=stories,source_hashes={str(oldpath.relative_to(ROOT)):digest(oldpath)},max_training_tokens=max(sizes),narrative_templates=64,narrative_variants=768)
 out.write_text(json.dumps(data,indent=2)+'\n');(ROOT/'docs/SMALL_PROSE_COVERAGE_TARGETS.md').write_text('# Reviewed continuation targets\n\n64 authored plots,12 name variants each; not768 independent plots.\n\n'+'\n\n'.join(f'## {k}\n\n{p}\n\n{t}' for k,p,t in TEMPLATES+NEW));print('Frozen64 plots/768 variants;pool sizes', {k:len(v) for k,v in groups.items()},'max tokens',max(sizes))
if __name__=='__main__':main()
