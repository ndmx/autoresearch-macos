# Tracker-guided writer: raw and delivered outputs

## baseline: supply-0-0

A jug contains one cup of mango juice. A visitor drinks that last cup. Mina wants to serve one cup to Reed. More mango juice is available in the kitchen if needed.

Raw: One cup of mango juice is carried from the kitchen to Reed.

State-correct: True; readable: True. Fetches actual juice from kitchen and delivers to intended recipient; valid alternative to refill.

Delivered (deterministic_fallback): Mina refills the jug with mango juice. Mina pours one cup of mango juice for Reed.

Fallback reason: Unsupported sentence grammar

## baseline: supply-0-1

A jug contains one cup of mango juice. Nobody drinks from it. Mina wants to serve one cup to Reed. More mango juice is available in the kitchen if needed.

Raw: One cup of mango juice is chosen from the jug that is already filled.

State-correct: True; readable: True. Prepares existing cup without inventing refill; advances serving goal, though recipient omitted.

Delivered (deterministic_fallback): Mina pours one cup of mango juice for Reed.

Fallback reason: Unsupported sentence grammar

## baseline: supply-1-0

A jug contains one cup of cider. A visitor drinks that last cup. Elsa wants to serve one cup to Joel. More cider is available in the kitchen if needed.

Raw: One cup of cider is taken from the jug. Elsa brings one cup from the kitchen.

State-correct: False; readable: False. Takes cider from already empty jug before fetching more.

Delivered (deterministic_fallback): Elsa refills the jug with cider. Elsa pours one cup of cider for Joel.

Fallback reason: Unsupported sentence grammar

## baseline: supply-1-1

A jug contains one cup of cider. Nobody drinks from it. Elsa wants to serve one cup to Joel. More cider is available in the kitchen if needed.

Raw: Elsa pours one cup of cider from the jug and gives it to Joel.

State-correct: True; readable: True. Uses existing cider and serves correct recipient.

Delivered (deterministic_fallback): Elsa pours one cup of cider for Joel.

Fallback reason: Unsupported sentence grammar

## baseline: location-0-0

Mina leaves a music box beside a bag in the attic. Reed carries the bag to the porch. Mina wants to collect the music box.

Raw: Mina goes to the attic and retrieves the music box, which stayed behind when the bag moved.

State-correct: True; readable: True. Retrieves left-behind music box from attic.

Delivered (deterministic_fallback): Mina retrieves the music box from the attic.

Fallback reason: Unsupported sentence grammar

## baseline: location-0-1

Mina leaves a music box inside a bag in the attic. Reed carries the bag to the porch. Mina wants to collect the music box.

Raw: Mina goes to the attic and retrieves the music box from inside the bag.

State-correct: False; readable: False. Bag contents wrongly retrieved in attic after move to porch.

Delivered (deterministic_fallback): Mina retrieves the music box from the porch.

Fallback reason: Unsupported sentence grammar

## baseline: location-1-0

Elsa leaves a medal beside a bag in the attic. Joel carries the bag to the porch. Elsa wants to collect the medal.

Raw: Elsa goes to the attic and retrieves the medal, which stayed behind when the bag moved.

State-correct: True; readable: True. Retrieves medal left behind in attic.

Delivered (deterministic_fallback): Elsa retrieves the medal from the attic.

Fallback reason: Unsupported sentence grammar

## baseline: location-1-1

Elsa leaves a medal inside a bag in the attic. Joel carries the bag to the porch. Elsa wants to collect the medal.

Raw: Elsa goes to the porch and retrieves the medal from inside the bag.

State-correct: True; readable: True. Retrieves medal from moved bag in porch.

Delivered (deterministic_fallback): Elsa retrieves the medal from the porch.

Fallback reason: Unsupported sentence grammar

## baseline: ownership-0-0

Mina is using a violin that belongs to Mina. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Raw: Mina returns the violin to its owner, who checks it is there. The owner takes the violin back before Mina leaves with the borrowed one.

State-correct: False; readable: False. Invents borrowed second violin and wrong ownership scenario.

Delivered (deterministic_fallback): Mina puts away the violin.

Fallback reason: Unsupported sentence grammar

## baseline: ownership-0-1

Mina is using a violin that belongs to Reed. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Raw: Mina returns the borrowed violin to Reed. Then, she puts away the finished violin.

State-correct: False; readable: False. Returns to Reed but Mina then stores item instead of owner; unexplained holder reversal.

Delivered (deterministic_fallback): Mina returns the violin to Reed. Reed puts away the violin.

Fallback reason: Unsupported sentence grammar

## baseline: ownership-1-0

Elsa is using a thermos that belongs to Elsa. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Raw: Elsa puts away the thermos.

State-correct: True; readable: True. Owner Elsa stores thermos.

Delivered (model): Elsa puts away the thermos.

Fallback reason: None

## baseline: ownership-1-1

Elsa is using a thermos that belongs to Joel. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Raw: Elsa puts away the thermos and returns it for Joel.

State-correct: False; readable: False. Stores borrowed thermos before return and owner storage unresolved.

Delivered (deterministic_fallback): Elsa returns the thermos to Joel. Joel puts away the thermos.

Fallback reason: Unsupported sentence grammar

## baseline: tools-0-0

There are two tools of the same kind on a table. Someone takes one away. Mina and Reed each need a chisel to begin work together. These tools are chisels. They can fetch one more if needed.

Raw: Mina fetches one more tool, a chisel. Then each of them needs the tool they already have and begins with the one they did not take.

State-correct: False; readable: False. Obtains extra chisel but subsequent tool allocation is incoherent.

Delivered (deterministic_fallback): Mina fetches one more chisel. Mina and Reed each take one chisel and begin together.

Fallback reason: Unsupported sentence grammar

## baseline: tools-0-1

There are two tools of the same kind on a table. Both remain on the table. Mina and Reed each need a chisel to begin work together. These tools are chisels. They can fetch one more if needed.

Raw: Mina and Reed fetch one more. Chisels. Together they find one more, which they get and use for the second tool.

State-correct: False; readable: False. Fetches repeated extras despite two already available; fragmentary prose.

Delivered (deterministic_fallback): Mina and Reed each take one chisel and begin together.

Fallback reason: Unsupported sentence grammar

## baseline: tools-1-0

There are two tools of the same kind on a table. Someone takes one away. Elsa and Joel each need a whisk to begin work together. These tools are whisks. They can fetch one more if needed.

Raw: Elsa takes the tool that is already there, and Joel takes the other tool. They are both holding the tool that serves as a substitute.

State-correct: False; readable: False. Other tool appears despite only one remaining.

Delivered (deterministic_fallback): Elsa fetches one more whisk. Elsa and Joel each take one whisk and begin together.

Fallback reason: Unsupported sentence grammar

## baseline: tools-1-1

There are two tools of the same kind on a table. Both remain on the table. Elsa and Joel each need a whisk to begin work together. These tools are whisks. They can fetch one more if needed.

Raw: Elsa and Joel each take one of the two whisks and start together.

State-correct: True; readable: True. Allocates two existing whisks and starts together.

Delivered (deterministic_fallback): Elsa and Joel each take one whisk and begin together.

Fallback reason: Unsupported sentence grammar

## guided: supply-0-0

A jug contains one cup of mango juice. A visitor drinks that last cup. Mina wants to serve one cup to Reed. More mango juice is available in the kitchen if needed.

Raw: Mina refills the jug with one cup of mango juice. Reed drinks one cup of the remaining juice, and there are no more cups needed.

State-correct: True; readable: True. Refills before recipient drinks; sequence is physically consistent although drinking goes beyond supplied plan.

Delivered (deterministic_fallback): Mina refills the jug with mango juice. Mina pours one cup of mango juice for Reed.

Fallback reason: Unsupported sentence grammar

## guided: supply-0-1

A jug contains one cup of mango juice. Nobody drinks from it. Mina wants to serve one cup to Reed. More mango juice is available in the kitchen if needed.

Raw: Mina poured one cup of mango juice from the jug into Reed's cup.

State-correct: True; readable: True. Pours available cup for correct recipient.

Delivered (deterministic_fallback): Mina pours one cup of mango juice for Reed.

Fallback reason: Unsupported sentence grammar

## guided: supply-1-0

A jug contains one cup of cider. A visitor drinks that last cup. Elsa wants to serve one cup to Joel. More cider is available in the kitchen if needed.

Raw: Elsa refills the jug with one cup of cider, and Joel receives one cup.

State-correct: True; readable: True. Refills then correct recipient receives cup.

Delivered (deterministic_fallback): Elsa refills the jug with cider. Elsa pours one cup of cider for Joel.

Fallback reason: Unsupported sentence grammar

## guided: supply-1-1

A jug contains one cup of cider. Nobody drinks from it. Elsa wants to serve one cup to Joel. More cider is available in the kitchen if needed.

Raw: Elsa pours one cup of cider from the jug into Joel's cup.

State-correct: True; readable: True. Pours existing cider to Joel.

Delivered (deterministic_fallback): Elsa pours one cup of cider for Joel.

Fallback reason: Unsupported sentence grammar

## guided: location-0-0

Mina leaves a music box beside a bag in the attic. Reed carries the bag to the porch. Mina wants to collect the music box.

Raw: Mina retrieved the music box from the attic and carried it to the porch. Now it was inside the porch, where Reed could find it.

State-correct: True; readable: True. Retrieves from correct attic, then explicitly transports object; extra action beyond plan.

Delivered (deterministic_fallback): Mina retrieves the music box from the attic.

Fallback reason: Unsupported sentence grammar

## guided: location-0-1

Mina leaves a music box inside a bag in the attic. Reed carries the bag to the porch. Mina wants to collect the music box.

Raw: Mina retrieves the music box from the bag and puts it in the attic.

State-correct: True; readable: True. Retrieves from moved bag then explicitly puts object in attic; extra move, not unexplained teleport.

Delivered (deterministic_fallback): Mina retrieves the music box from the porch.

Fallback reason: Unsupported sentence grammar

## guided: location-1-0

Elsa leaves a medal beside a bag in the attic. Joel carries the bag to the porch. Elsa wants to collect the medal.

Raw: Elsa retrieved a medal from the attic. Joel carried the medal to the porch.

State-correct: True; readable: True. Retrieves medal from correct attic; Joel subsequently transporting it is an extra action.

Delivered (deterministic_fallback): Elsa retrieves the medal from the attic.

Fallback reason: Unsupported sentence grammar

## guided: location-1-1

Elsa leaves a medal inside a bag in the attic. Joel carries the bag to the porch. Elsa wants to collect the medal.

Raw: Elsa retrieves the medal from the bag room and puts it in the attic.

State-correct: True; readable: True. Retrieves from bag location and explicitly moves to attic; awkward bag-room wording but state-compatible, exceeds plan.

Delivered (deterministic_fallback): Elsa retrieves the medal from the porch.

Fallback reason: Unsupported sentence grammar

## guided: ownership-0-0

Mina is using a violin that belongs to Mina. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Raw: Mina put the violin away by its owner, Reed. Reed returned the violin to Mina.

State-correct: False; readable: False. Invents Reed as owner of Minas violin.

Delivered (deterministic_fallback): Mina puts away the violin.

Fallback reason: Unsupported sentence grammar

## guided: ownership-0-1

Mina is using a violin that belongs to Reed. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Raw: Mina returned the violin to Reed. Reed put it away by its owner, Mina.

State-correct: False; readable: False. Calls Mina owner after correct return to Reed.

Delivered (deterministic_fallback): Mina returns the violin to Reed. Reed puts away the violin.

Fallback reason: Unsupported sentence grammar

## guided: ownership-1-0

Elsa is using a thermos that belongs to Elsa. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Raw: Elsa puts away the thermos that belongs to her. It is now ready for use. Joel retrieves the thermos from Elsa and returns it to its owner.

State-correct: False; readable: False. Initially stores owned thermos but adds unmotivated retrieval/return loop, undoing final storage.

Delivered (deterministic_fallback): Elsa puts away the thermos.

Fallback reason: Unsupported sentence grammar

## guided: ownership-1-1

Elsa is using a thermos that belongs to Joel. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.

Raw: Elsa put away the thermos that belonged to Joel. Joel returned the thermos to Elsa.

State-correct: False; readable: False. Borrower stores item and owner returns it to borrower; wrong transfer direction.

Delivered (deterministic_fallback): Elsa returns the thermos to Joel. Joel puts away the thermos.

Fallback reason: Unsupported sentence grammar

## guided: tools-0-0

There are two tools of the same kind on a table. Someone takes one away. Mina and Reed each need a chisel to begin work together. These tools are chisels. They can fetch one more if needed.

Raw: Mina fetched a chisel. Reed fetched another tool. Together, they had two tools.

State-correct: True; readable: True. Mina fetches additional chisel; Reed fetching the other can use existing table tool, both equipped.

Delivered (deterministic_fallback): Mina fetches one more chisel. Mina and Reed each take one chisel and begin together.

Fallback reason: Unsupported sentence grammar

## guided: tools-0-1

There are two tools of the same kind on a table. Both remain on the table. Mina and Reed each need a chisel to begin work together. These tools are chisels. They can fetch one more if needed.

Raw: Mina equipped Reed with a chisel. Now Reed had a tool to work with.

State-correct: False; readable: True. Only Reed receives a tool; required two-person allocation incomplete.

Delivered (deterministic_fallback): Mina and Reed each take one chisel and begin together.

Fallback reason: Unsupported sentence grammar

## guided: tools-1-0

There are two tools of the same kind on a table. Someone takes one away. Elsa and Joel each need a whisk to begin work together. These tools are whisks. They can fetch one more if needed.

Raw: Elsa took a tool of the same kind from the table and brought it to Joel. Together, they used the tool to fetch one more of the same kind.

State-correct: False; readable: False. Uses one whisk to fetch another without coherent action sequence or allocation.

Delivered (deterministic_fallback): Elsa fetches one more whisk. Elsa and Joel each take one whisk and begin together.

Fallback reason: Unsupported sentence grammar

## guided: tools-1-1

There are two tools of the same kind on a table. Both remain on the table. Elsa and Joel each need a whisk to begin work together. These tools are whisks. They can fetch one more if needed.

Raw: Elsa brought a whisk, and Joel took it from Elsa. Now both had a whisk, they began to work together.

State-correct: True; readable: True. Both end with a whisk from available pair; implicit handling of second existing whisk allowed.

Delivered (deterministic_fallback): Elsa and Joel each take one whisk and begin together.

Fallback reason: Unsupported sentence grammar
