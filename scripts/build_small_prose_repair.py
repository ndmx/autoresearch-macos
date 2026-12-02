"""Reviewed short-continuation templates; deterministic renaming, fresh frozen checks."""
import hashlib,json,random
from pathlib import Path
from build_small_sft import tracking,instruction,STORY_SYSTEM
from build_smollm2_stress import make,names
ROOT=Path(__file__).resolve().parents[1];REC=ROOT/'docs/records'
# Each target advances the stated goal without silently relocating or duplicating an object.
TEMPLATES=[
('repair_cart','{a} was taking apples to a neighbor in a small cart. One wheel came loose near the gate.','{a} stopped and set the apples beside the cart. {b} helped fasten the wheel, and they put the apples back before continuing to the neighbor.'),
('wet_parcel','{a} had a paper parcel to deliver. Rain began before {a} reached the next street.','{a} sheltered under a porch and slipped the parcel into a waterproof bag. When the rain eased, {a} carried the dry parcel to its owner.'),
('shared_tools','{a} borrowed a hammer from {b} to mend a chair. The chair was ready before lunch.','{a} checked that the chair was steady, then carried the hammer back to {b}. With the borrowed tool returned, {a} sat down for lunch.'),
('spill_cleanup','{a} carried a jug of water toward the table. A little water spilled onto the floor.','{a} set the jug safely on the table and wiped the wet floor with a cloth. Once the floor was dry, {a} poured the remaining water into the cups.'),
('warm_coat','{a} left a coat on a hook by the door. The afternoon became cold while {a} was outside.','{a} went back to the door and took the coat from the hook. After putting it on, {a} returned outside feeling warmer.'),
('garden_path','{a} wanted to bring a basket of tomatoes inside. A fallen branch blocked the garden path.','{a} put the basket down and moved the branch off the path. Then {a} picked up the basket and carried the tomatoes into the house.'),
('missing_piece','{a} and {b} were doing a puzzle. One piece had slipped under the table.','They looked beneath the table and found the missing piece. {b} picked it up, and {a} fitted it into the empty space in the puzzle.'),
('wet_paint','{a} had just painted a sign for the fair. {b} reached out to carry it while the paint was still wet.','{a} asked {b} to wait until the paint dried. Later, they held the dry sign by its edges and took it to the fair without smearing the letters.'),
('food_cover','{a} set a bowl of berries on a bench for the picnic. Ants began crawling toward it.','{a} lifted the bowl before the ants reached the berries. {b} cleared a clean place on the table, and they set the covered bowl there.'),
('wrong_turn','{a} was walking to the bakery with a shopping list. At the corner, {a} noticed a sign pointing the other way.','{a} stopped to read the sign and checked the list. After turning back to the corner, {a} followed the sign to the bakery.'),
('torn_handle','{a} was carrying library books in a bag. The handle began to tear.','{a} put the bag down before the books fell. {b} brought a sturdy bag, and they moved the books into it before walking to the library.'),
('dry_clothes','{a} hung washed clothes on a line. Dark clouds appeared while the clothes were still outside.','{a} checked the sky and brought the clothes indoors before the rain began. {b} helped spread the damp clothes on a rack to finish drying.'),
('tight_lid','{a} wanted to put homemade soup into a container for {b}. The lid would not close because the container was too full.','{a} poured a little soup into a separate bowl. With space at the top, the lid closed securely, and {a} carried the sealed container to {b}.'),
('dropped_ticket','{a} put a ticket in a pocket before leaving for the bus. The ticket fell onto the doorstep as {a} took out a handkerchief.','{a} noticed the ticket on the doorstep and picked it up. After placing it in a zipped pocket, {a} continued to the bus stop.'),
('pet_gate','{a} opened the garden gate to bring in a large box. A puppy walked toward the opening.','{b} gently held the puppy while {a} carried the box through. {a} closed the gate before {b} let the puppy run around the garden again.'),
('cold_meal','{a} had prepared a meal for {b}. A delay meant that the food had cooled before {b} arrived.','{a} warmed the food again and checked that it was ready to eat. When {b} arrived, they sat down together to enjoy the warm meal.'),
('broken_pencil','{a} was drawing a map for {b}. The pencil point broke before the last road was marked.','{a} sharpened the pencil and brushed away the shavings. Then {a} finished drawing the road and handed the completed map to {b}.'),
('open_window','{a} laid some drawings on a desk beside an open window. A breeze lifted the corner of one sheet.','{a} closed the window and gathered the drawings into a folder. With the papers secure, {a} returned to the unfinished picture.'),
('spare_cup','{a} put out two cups for a visit from {b}. Another guest arrived with {b}.','{a} welcomed the extra guest and fetched a third cup from the shelf. Now everyone had a cup, and {a} poured the drinks.'),
('slow_crossing','{a} was carrying a cake across a slippery porch. {b} noticed the wet boards.','{b} warned {a} to stop and wiped the boards dry. {a} crossed carefully with both hands under the cake and placed it safely on the table.'),
('empty_feeder','{a} checked the bird feeder before breakfast. It was empty, but a bag of seed was in the shed.','{a} fetched the seed from the shed and filled the feeder. After closing the bag and returning it to the shed, {a} watched the birds arrive.'),
('wrong_label','{a} packed two boxes, one with socks and one with towels. The label on the socks box said towels.','{a} opened the boxes to check their contents. After replacing the wrong label with one that said socks, {a} put both boxes on the shelf.'),
('no_match','{a} wanted to mail a card to {b}. The address on the envelope was missing the house number.','{a} checked the address book and added the correct house number. With the address complete, {a} put a stamp on the envelope and mailed the card.'),
('bent_stem','{a} saw a tall plant leaning after a windy night. Its stem was bent but not broken.','{a} placed a small support beside the plant and tied the stem gently to it. The plant stood more steadily while {a} checked that the tie was not too tight.'),
('stuck_zip','{a} was packing a sweater into a suitcase. A corner of the sweater caught in the zipper.','{a} stopped pulling and carefully freed the fabric. After tucking the sweater inside, {a} closed the zipper without tearing it.'),
('small_shelf','{a} tried to put a tall vase on a low shelf. The vase would not fit beneath the shelf above.','{a} left the vase on the table and cleared a taller space in the cupboard. Then {a} moved the vase into the space where it fitted safely.'),
('shared_book','{a} was reading the only copy of a picture book. {b} wanted to see the pictures too.','{a} moved closer and held the book where they could both see. They turned the pages together and took turns describing their favorite pictures.'),
('loose_string','{a} had tied a bundle of sticks for a craft project. The knot loosened when {a} lifted the bundle.','{a} lowered the sticks to the ground and tied the string more securely. After testing the new knot, {a} carried the bundle to the worktable.'),
('muddy_boots','{a} returned from a walk with muddy boots. A clean rug lay just inside the door.','{a} stopped before stepping onto the rug and removed the boots outside. After leaving them on the boot tray, {a} went inside in clean socks.'),
('quiet_room','{a} wanted to practice a drum. {b} was resting in the next room.','{a} asked when it would be a good time to practice. They agreed to wait until {b} woke up, and {a} quietly read a book in the meantime.'),
('lost_route','{a} and {b} followed a marked trail through the woods. At a fork, they could not see the next marker.','They stayed together and returned to the last marker they had seen. From there, they spotted the sign pointing along the correct path and continued their walk.'),
('shared_water','{a} carried a bottle of water on a walk with {b}. {b} forgot to bring a drink.','{a} shared some water with {b} and kept enough for the rest of the walk. They stopped at a fountain later to refill the bottle.')]
TESTS=[
('A child was delivering a bowl of peas to a friend. The gate was closed, and the child needed both hands to hold the bowl.','Find a plausible way through the gate without dropping or duplicating the bowl.'),
('Arun stored a finished clay model on the top shelf. His sister wanted to clear the lower shelf for her books.','Keep the model on the top shelf unless explicitly moved; avoid inventing damage.'),
('Two neighbors had one ladder between them. One needed to pick pears, and the other wanted to clean a gutter.','Coordinate access without duplicating the ladder.'),
('A girl put a wrapped gift behind a curtain. Her father opened a window, and the curtain moved in the breeze.','Keep the gift location consistent; wind moving curtain need not move gift.'),
('A boy promised to feed a neighbor\'s fish at noon. He noticed the clock was almost at twelve while he was playing.','Advance the feeding obligation without forgetting it.'),
('A squirrel gathered nuts in a hollow log. Rain began, but the opening of the log was sheltered beneath a branch.','Respect sheltered storage rather than silently washing nuts away.'),
('Three friends each brought a bowl to a soup stall. A fourth friend joined them without a bowl.','Resolve the missing bowl without changing the initial count.'),
('An artist needed to take a large drawing across town. The drawing was too wide for the bag on the table.','Address the size constraint explicitly.'),
('A child left a toy train beside the sofa and went to wash some brushes. Later, the child wanted to play with the train again.','Recover the train from its stated place or explain a move.'),
('A woman had promised to bring a repaired clock back to its owner. The clock was working again, but it was nearly closing time at the owner\'s shop.','Advance return goal with consistent ownership and timing.'),
('A hedgehog wanted to bring a fresh loaf home. The path was muddy, and the loaf was wrapped only in paper.','Protect the loaf or avoid mud; preserve transport goal.'),
('A child put a red glove in a basket and a green scarf on a chair. A friend picked up the basket to move it to the hallway.','Keep glove with basket and scarf on chair unless actions change them.'),
('A boy was carrying a tray with two glass jars. A dog lay asleep in the narrow doorway ahead.','Navigate obstacle without unexplained object loss.'),
('A girl had nearly finished sewing a patch onto a bag. Her thread ran out before the last corner was attached.','Resolve shortage to finish patch.'),
('A family wanted to eat outside, but their only picnic blanket was damp. The sun was shining on a nearby fence.','Use a plausible drying plan before sitting on blanket.'),
('A child promised to save a cookie for a friend. The friend was late, and the child began to feel hungry.','Preserve or explicitly handle promise without silently eating reserved cookie.')]
def main():
 from transformers import AutoTokenizer
 p=REC/'small-prose-repair-data.json';assert not p.exists();oldpath=REC/'small-sft-data.json';old=json.loads(oldpath.read_text());narrative=[];rng=random.Random(310109);people=['Ada','Finn','Iris','Noel','Rosa','Theo','Uma','Will','Zara','Owen','June','Max','Cora','Eli','Nia','Hugo','Alma','Ben','Cleo','Dara','Enzo','Faye','Gus','Hana','Ivan','Jade','Kira','Liam','Milo','Nora','Opal','Pia','Quinn','Remy','Seth','Tara']
 for kind,prompt,target in TEMPLATES:
  pairs=[(a,rng.choice([b for b in people if b!=a])) for a in rng.sample(people,32)]
  for i,(a,b) in enumerate(pairs):narrative.append(dict(id=f'repair-{kind}-{i}',kind='story',category='reviewed_short_prose',template=kind,system=STORY_SYSTEM,prompt=prompt.format(a=a,b=b),answer=target.format(a=a,b=b)))
 groups=dict(old['groups']);groups['story']=narrative+[r for r in old['groups']['story'] if r['category']=='checked_state_summary'];assert len(groups['story'])==1280
 test=tracking(330109,8)+instruction(340109,32);rng=random.Random(350109)
 for i in range(8):
  n=names(rng);a,b,c,obj,other,s,e,t=n;events=[('drop',a,obj),('drop',a,other),('pickup',b,obj),('pickup',b,other),('move',b,e),('drop',b,obj if i%2==0 else other),('move',b,t),('move',c,e)]
  case=make(f'repair-composition-{i}','interleaved',n,events,False);test += [dict(r,kind='composition',slot=0 if r['primary'] else 1,story_id=case['group']) for r in case['rows']]
 storytests=[dict(id=f'repair-story-{i}',kind='story_generation',category='fresh',system=STORY_SYSTEM,prompt=prompt,review_constraint=constraint) for i,(prompt,constraint) in enumerate(TESTS)]
 trainprompts={r['prompt'] for rows in groups.values() for r in rows};assert len({r['prompt'] for r in narrative})==1024
 oldprompts={r['prompt'] for r in old['test']+old['story_tests']+old['development']}
 assert not oldprompts&{r['prompt'] for r in narrative+test+storytests}
 assert not trainprompts&{r['prompt'] for r in test+storytests}
 tok=AutoTokenizer.from_pretrained(ROOT/'data/smollm2-360m-instruct-v1',local_files_only=True);sizes=[]
 for rows in groups.values():
  for r in rows:
   pre=tok.apply_chat_template([dict(role='system',content=r['system']),dict(role='user',content=r['prompt'])],tokenize=True,add_generation_prompt=True);n=len(pre)+len(tok.encode(r['answer'],add_special_tokens=False))+1;assert n<=256;sizes.append(n)
 data=dict(groups=groups,development=old['development'],test=test,story_tests=storytests,source_hashes={str(oldpath.relative_to(ROOT)):hashlib.sha256(oldpath.read_bytes()).hexdigest()},max_training_tokens=max(sizes),narrative_templates=len(TEMPLATES),narrative_variants=len(narrative))
 p.write_text(json.dumps(data,indent=2)+'\n');(ROOT/'docs/SMALL_PROSE_REPAIR_TARGETS.md').write_text('# Reviewed short-continuation templates\n\n'+'\n\n'.join(f'## {kind}\n\n{p}\n\n{t}' for kind,p,t in TEMPLATES));print('Frozen',len(narrative),'renamings of',len(TEMPLATES),'reviewed plots; max tokens',max(sizes))
if __name__=='__main__':main()
