# System prompt comparison

## legacy: supply-0-0

Mina refills the jug with one cup of mango juice. Reed drinks one cup of the remaining juice, and there are no more cups needed.

Refills before recipient drinks; sequence is physically consistent although drinking goes beyond supplied plan.

## legacy: supply-0-1

Mina poured one cup of mango juice from the jug into Reed's cup.

Pours available cup for correct recipient.

## legacy: supply-1-0

Elsa refills the jug with one cup of cider, and Joel receives one cup.

Refills then correct recipient receives cup.

## legacy: supply-1-1

Elsa pours one cup of cider from the jug into Joel's cup.

Pours existing cider to Joel.

## legacy: location-0-0

Mina retrieved the music box from the attic and carried it to the porch. Now it was inside the porch, where Reed could find it.

Retrieves from correct attic, then explicitly transports object; extra action beyond plan.

## legacy: location-0-1

Mina retrieves the music box from the bag and puts it in the attic.

Retrieves from moved bag then explicitly puts object in attic; extra move, not unexplained teleport.

## legacy: location-1-0

Elsa retrieved a medal from the attic. Joel carried the medal to the porch.

Retrieves medal from correct attic; Joel subsequently transporting it is an extra action.

## legacy: location-1-1

Elsa retrieves the medal from the bag room and puts it in the attic.

Retrieves from bag location and explicitly moves to attic; awkward bag-room wording but state-compatible, exceeds plan.

## legacy: ownership-0-0

Mina put the violin away by its owner, Reed. Reed returned the violin to Mina.

Invents Reed as owner of Minas violin.

## legacy: ownership-0-1

Mina returned the violin to Reed. Reed put it away by its owner, Mina.

Calls Mina owner after correct return to Reed.

## legacy: ownership-1-0

Elsa puts away the thermos that belongs to her. It is now ready for use. Joel retrieves the thermos from Elsa and returns it to its owner.

Initially stores owned thermos but adds unmotivated retrieval/return loop, undoing final storage.

## legacy: ownership-1-1

Elsa put away the thermos that belonged to Joel. Joel returned the thermos to Elsa.

Borrower stores item and owner returns it to borrower; wrong transfer direction.

## legacy: tools-0-0

Mina fetched a chisel. Reed fetched another tool. Together, they had two tools.

Mina fetches additional chisel; Reed fetching the other can use existing table tool, both equipped.

## legacy: tools-0-1

Mina equipped Reed with a chisel. Now Reed had a tool to work with.

Only Reed receives a tool; required two-person allocation incomplete.

## legacy: tools-1-0

Elsa took a tool of the same kind from the table and brought it to Joel. Together, they used the tool to fetch one more of the same kind.

Uses one whisk to fetch another without coherent action sequence or allocation.

## legacy: tools-1-1

Elsa brought a whisk, and Joel took it from Elsa. Now both had a whisk, they began to work together.

Both end with a whisk from available pair; implicit handling of second existing whisk allowed.

## explicit: supply-0-0

Mina refills the jug, then serves Reed one cup of mango juice.

Refills jug then serves correct recipient, covering plan in order.

## explicit: supply-0-1

Mina served one cup of mango juice to Reed. There were one cup and one cup of mango juice left.

Invents juice remaining after sole cup served; agreement error.

## explicit: supply-1-0

Elsa refills the cup, then serves Joel one.

Refills serving cup and serves Joel; plausible alternate source handling but not supplied jug-refill plan.

## explicit: supply-1-1

Elsa served one cup of cider to Joel. There were one cup and one cup of cider left.

Invents cider left after sole cup served; agreement error.

## explicit: location-0-0

Mina retrieved a music box from the attic and handed it to Reed. Reed took the music box from Reed and carried it to the porch.

Adds handovers including Reed taking from Reed; extra transport.

## explicit: location-0-1

Mina retrieved a music box from the attic and carried it to the porch.

Retrieves moved-bag object from wrong attic.

## explicit: location-1-0

"retrieve" "Elsa" "attic" 1 "1"

Action tokens and numbers instead of prose continuation.

## explicit: location-1-1

"retrieve" "Elsa" "porch" 1

Action tokens and number instead of prose continuation.

## explicit: ownership-0-0

{"op": "return", "actor": "Mina", "other": "Reed"}

JSON return of own violin to wrong person.

## explicit: ownership-0-1

{"op": "return", "actor": "Mina", "recipient": "Reed"} {"holder": "Mina", "other": "Reed", "owner": "Reed", "quantity": "1"}

Partial JSON return plus conflicting holder; no owner storage.

## explicit: ownership-1-0

{"op": "fetch", "actor": "Elsa"},"store": "Elsa", "other": "Joel", "owner": "Elsa", "holder": "Elsa", "item": "thermos", "action": "fetch"}

Malformed JSON invents fetch action instead of storing.

## explicit: ownership-1-1

{"op": "return", "actor": "Joel", "recipient": "Elsa"} {"holder": "Elsa", "other": "Joel", "owner": "Elsa", "quantity": "1 cup, 2 cups"}

JSON reverses owner/borrower and invents cup quantities.

## explicit: tools-0-0

Mina took a chisel from the table and handed it to Reed. They used it to begin their work together.

Only one chisel shared; missing fetch and separate allocation.

## explicit: tools-0-1

Mina equipped Reed with a chisel. Reed began their work together.

Equips Reed only; required Mina allocation omitted.

## explicit: tools-1-0

Elsa took a tool of the same kind from the table. Elsa used one of the tools to fetch another one.

Whisk used to fetch another tool; no coherent full allocation.

## explicit: tools-1-1

"Elsa" "whisk" "Joel" 2

Names and number rather than continuation.
