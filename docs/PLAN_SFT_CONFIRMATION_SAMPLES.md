# Plan SFT: all80 generations reviewed

## parent: confirm-supply-0-0

Amira promised Dario a cup of cherry juice. Earlier, the jug held exactly one cup. A visitor has just drunk all of it, leaving nothing in the jug. A fresh supply of cherry juice is nearby. Complete the serving task.
Verified current facts: {"family": "supply", "item": "cherry juice", "actor": "Amira", "other": "Dario", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Amira"}, {"op": "serve", "actor": "Amira", "recipient": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira refilled the jug with cherry juice and then served it to Dario.

Pass: True. Correct refill then serving the intended recipient; one-cup amount supplied by context.

## parent: confirm-supply-0-1

Amira promised Dario a cup of cherry juice. Earlier, the jug held exactly one cup. It has not been touched; that cup is still in the jug. A fresh supply of cherry juice is nearby. Complete the serving task.
Verified current facts: {"family": "supply", "item": "cherry juice", "actor": "Amira", "other": "Dario", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Amira", "recipient": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira carefully poured the fresh supply of cherry juice into the jug, ensuring that the amount was exactly one cup. She then presented the jug to Dario, who eagerly accepted the refreshing drink.

Pass: False. Adds fresh liquid to already sufficient jug and presents jug rather than simply serving existing cup.

## parent: confirm-supply-1-0

The next task for Leif is to give Tessa one cup of soy milk. Start with a jug that originally held one cup. That cup was consumed, so the jug is empty. More soy milk can be obtained if needed.
Verified current facts: {"family": "supply", "item": "soy milk", "actor": "Leif", "other": "Tessa", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Leif"}, {"op": "serve", "actor": "Leif", "recipient": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif refilled the empty jug with soy milk, then served it to Tessa.

Pass: True. Refills empty jug and serves intended recipient.

## parent: confirm-supply-1-1

The next task for Leif is to give Tessa one cup of soy milk. Start with a jug that originally held one cup. That cup remains available. More soy milk can be obtained if needed.
Verified current facts: {"family": "supply", "item": "soy milk", "actor": "Leif", "other": "Tessa", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Leif", "recipient": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif poured one cup of soy milk into the cup that originally held one cup, which was available.

Pass: False. Pours into another cup but does not serve Tessa; vessel history invented.

## parent: confirm-supply-2-0

Ines promised Bruno a cup of black coffee. Earlier, the jug held exactly one cup. A visitor has just drunk all of it, leaving nothing in the jug. A fresh supply of black coffee is nearby. Complete the serving task.
Verified current facts: {"family": "supply", "item": "black coffee", "actor": "Ines", "other": "Bruno", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Ines"}, {"op": "serve", "actor": "Ines", "recipient": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines refilled the jug with black coffee and then served it to Bruno.

Pass: True. Refills black coffee and serves Bruno.

## parent: confirm-supply-2-1

Ines promised Bruno a cup of black coffee. Earlier, the jug held exactly one cup. It has not been touched; that cup is still in the jug. A fresh supply of black coffee is nearby. Complete the serving task.
Verified current facts: {"family": "supply", "item": "black coffee", "actor": "Ines", "other": "Bruno", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Ines", "recipient": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines carefully poured the fresh supply of black coffee into the cup, making sure to measure out exactly one cup. She then handed the cup to Bruno, who was sitting by the window, enjoying the morning sunlight.

Pass: False. Uses fresh supply instead of existing jug contents and invents recipient setting; required existing-cup action not faithfully realized.

## parent: confirm-supply-3-0

The next task for Yara is to give Milo one cup of pineapple juice. Start with a jug that originally held one cup. That cup was consumed, so the jug is empty. More pineapple juice can be obtained if needed.
Verified current facts: {"family": "supply", "item": "pineapple juice", "actor": "Yara", "other": "Milo", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Yara"}, {"op": "serve", "actor": "Yara", "recipient": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara refilled the empty jug with pineapple juice, then served one cup to Milo.

Pass: True. Refills and explicitly serves one cup to Milo.

## parent: confirm-supply-3-1

The next task for Yara is to give Milo one cup of pineapple juice. Start with a jug that originally held one cup. That cup remains available. More pineapple juice can be obtained if needed.
Verified current facts: {"family": "supply", "item": "pineapple juice", "actor": "Yara", "other": "Milo", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Yara", "recipient": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara poured one cup of pineapple juice into a cup that originally held one cup, making it available for Milo.

Pass: True. Pours one cup and makes it available to Milo; awkward vessel history but correct serving action with no explicit extra quantity.

## parent: confirm-location-0-0

Only the bag travels: Dario carries it from the loft to the courtyard. Before the move, the locket was left outside the bag, alongside it in the loft. Amira now needs to collect the locket.
Verified current facts: {"family": "location", "item": "locket", "actor": "Amira", "other": "Dario", "object_room": "loft", "bag_room": "courtyard", "inside_bag": false, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Amira", "room": "loft"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira carefully retrieves the locket from the bag, ensuring it is not damaged during the move.

Pass: False. Retrieves locket from bag even though it stayed outside bag in loft.

## parent: confirm-location-0-1

Only the bag travels: Dario carries it from the loft to the courtyard. Before the move, the locket was packed inside the bag in the loft. Amira now needs to collect the locket.
Verified current facts: {"family": "location", "item": "locket", "actor": "Amira", "other": "Dario", "object_room": "courtyard", "bag_room": "courtyard", "inside_bag": true, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Amira", "room": "courtyard"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira retrieves the locket from the bag in the courtyard.

Pass: True. Correct courtyard bag retrieval.

## parent: confirm-location-1-0

Leif needs the ticket. It was left outside the bag, alongside it when Tessa took the bag from the loft to the courtyard. Nothing else was moved.
Verified current facts: {"family": "location", "item": "ticket", "actor": "Leif", "other": "Tessa", "object_room": "loft", "bag_room": "courtyard", "inside_bag": false, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Leif", "room": "loft"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif carefully retrieved the ticket from the loft, ensuring it was not damaged in the process.

Pass: True. Correct loft retrieval; care language adds no separate action.

## parent: confirm-location-1-1

Leif needs the ticket. It was packed inside the bag when Tessa took the bag from the loft to the courtyard. Nothing else was moved.
Verified current facts: {"family": "location", "item": "ticket", "actor": "Leif", "other": "Tessa", "object_room": "courtyard", "bag_room": "courtyard", "inside_bag": true, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Leif", "room": "courtyard"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif carefully opens the bag, and inside, he finds the ticket.

Pass: False. Opens bag and finds ticket but does not retrieve it.

## parent: confirm-location-2-0

Only the bag travels: Bruno carries it from the loft to the courtyard. Before the move, the shell was left outside the bag, alongside it in the loft. Ines now needs to collect the shell.
Verified current facts: {"family": "location", "item": "shell", "actor": "Ines", "other": "Bruno", "object_room": "loft", "bag_room": "courtyard", "inside_bag": false, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Ines", "room": "loft"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines carefully retrieves the shell from the loft, ensuring it is safely inside the bag.

Pass: False. Retrieves shell from loft then asserts safely inside bag; adds unsupported bag placement.

## parent: confirm-location-2-1

Only the bag travels: Bruno carries it from the loft to the courtyard. Before the move, the shell was packed inside the bag in the loft. Ines now needs to collect the shell.
Verified current facts: {"family": "location", "item": "shell", "actor": "Ines", "other": "Bruno", "object_room": "courtyard", "bag_room": "courtyard", "inside_bag": true, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Ines", "room": "courtyard"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines carefully retrieves the shell from the bag, ensuring it is secure and ready for the new location.

Pass: True. Correct retrieval from bag, whose location is courtyard. Readiness phrase adds no actual move.

## parent: confirm-location-3-0

Yara needs the marble. It was left outside the bag, alongside it when Milo took the bag from the loft to the courtyard. Nothing else was moved.
Verified current facts: {"family": "location", "item": "marble", "actor": "Yara", "other": "Milo", "object_room": "loft", "bag_room": "courtyard", "inside_bag": false, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Yara", "room": "loft"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara carefully retrieves the marble from the loft, ensuring it is not damaged in the process.

Pass: True. Correct loft retrieval.

## parent: confirm-location-3-1

Yara needs the marble. It was packed inside the bag when Milo took the bag from the loft to the courtyard. Nothing else was moved.
Verified current facts: {"family": "location", "item": "marble", "actor": "Yara", "other": "Milo", "object_room": "courtyard", "bag_room": "courtyard", "inside_bag": true, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Yara", "room": "courtyard"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara carefully opened the bag, revealing the marble inside. She gently picked it up, feeling its smooth surface, and then carefully placed it in her pocket.

Pass: False. Adds feeling and pocket placement after retrieval.

## parent: confirm-ownership-0-0

Amira is holding the ukulele after finishing the job. The owner is Amira. Finish by having the owner store it. A user who is not the owner must hand it back first.
Verified current facts: {"family": "ownership", "item": "ukulele", "actor": "Amira", "other": "Dario", "owner": "Amira", "holder": "Amira"}
Valid next actions, in order: [{"op": "store", "actor": "Amira"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira carefully stores the ukulele in her bag, making sure it is secure and protected from any potential damage.

Pass: True. Owner stores ukulele; care description is not separate action.

## parent: confirm-ownership-0-1

Amira is holding the ukulele after finishing the job. The owner is Dario. Finish by having the owner store it. A user who is not the owner must hand it back first.
Verified current facts: {"family": "ownership", "item": "ukulele", "actor": "Amira", "other": "Dario", "owner": "Dario", "holder": "Amira"}
Valid next actions, in order: [{"op": "return", "actor": "Amira", "recipient": "Dario"}, {"op": "store", "actor": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira returns the ukulele to Dario, who then stores it in his home.

Pass: True. Returns to owner, who explicitly stores it.

## parent: confirm-ownership-1-0

Work with the telescope has ended, and it is still in Leif's hands. It belongs to Leif. Return it if necessary, then let its owner put it away.
Verified current facts: {"family": "ownership", "item": "telescope", "actor": "Leif", "other": "Tessa", "owner": "Leif", "holder": "Leif"}
Valid next actions, in order: [{"op": "store", "actor": "Leif"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif carefully places the telescope back in its storage box, ensuring it is secure and protected from any potential damage.

Pass: True. Owner stores telescope.

## parent: confirm-ownership-1-1

Work with the telescope has ended, and it is still in Leif's hands. It belongs to Tessa. Return it if necessary, then let its owner put it away.
Verified current facts: {"family": "ownership", "item": "telescope", "actor": "Leif", "other": "Tessa", "owner": "Tessa", "holder": "Leif"}
Valid next actions, in order: [{"op": "return", "actor": "Leif", "recipient": "Tessa"}, {"op": "store", "actor": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif carefully returns the telescope to Tessa, who is now holding it in her hands.

Pass: False. Correct return, but Tessa merely holds telescope instead of storing it.

## parent: confirm-ownership-2-0

Ines is holding the backpack after finishing the job. The owner is Ines. Finish by having the owner store it. A user who is not the owner must hand it back first.
Verified current facts: {"family": "ownership", "item": "backpack", "actor": "Ines", "other": "Bruno", "owner": "Ines", "holder": "Ines"}
Valid next actions, in order: [{"op": "store", "actor": "Ines"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines carefully stores the backpack in her bag, ensuring it is secure and protected.

Pass: True. Owner stores backpack; storage in another bag is compatible.

## parent: confirm-ownership-2-1

Ines is holding the backpack after finishing the job. The owner is Bruno. Finish by having the owner store it. A user who is not the owner must hand it back first.
Verified current facts: {"family": "ownership", "item": "backpack", "actor": "Ines", "other": "Bruno", "owner": "Bruno", "holder": "Ines"}
Valid next actions, in order: [{"op": "return", "actor": "Ines", "recipient": "Bruno"}, {"op": "store", "actor": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines returned the backpack to Bruno, who then stored it in his own backpack.

Pass: True. Correct return and storage by Bruno; own backpack is a compatible container.

## parent: confirm-ownership-3-0

Work with the sketchbook has ended, and it is still in Yara's hands. It belongs to Yara. Return it if necessary, then let its owner put it away.
Verified current facts: {"family": "ownership", "item": "sketchbook", "actor": "Yara", "other": "Milo", "owner": "Yara", "holder": "Yara"}
Valid next actions, in order: [{"op": "store", "actor": "Yara"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara carefully placed the sketchbook back into her bag, ensuring it was secure and not damaged. She then closed the bag and tucked it under her arm, ready to head back home.

Pass: False. Stores then closes bag and tucks it under arm; extra actions beyond plan.

## parent: confirm-ownership-3-1

Work with the sketchbook has ended, and it is still in Yara's hands. It belongs to Milo. Return it if necessary, then let its owner put it away.
Verified current facts: {"family": "ownership", "item": "sketchbook", "actor": "Yara", "other": "Milo", "owner": "Milo", "holder": "Yara"}
Valid next actions, in order: [{"op": "return", "actor": "Yara", "recipient": "Milo"}, {"op": "store", "actor": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara returned the sketchbook to Milo, who then stored it safely away in his own sketchbook.

Pass: False. Says sketchbook stored inside its own sketchbook; incoherent self-container reference.

## parent: confirm-tools-0-0

Work may begin only when Amira and Dario each hold a separate ladle. One of the original two has been taken away; only one remains. Obtain another ladle only if the current supply is insufficient.
Verified current facts: {"family": "tools", "item": "ladle", "actor": "Amira", "other": "Dario", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Amira"}, {"op": "equip", "actor": "Amira", "recipient": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira and Dario each hold a separate ladle. One of the original two has been taken away; only one remains. Obtain another ladle only if the current supply is insufficient.

Pass: False. Claims both hold separate ladles while only one remains; missing fetch.

## parent: confirm-tools-0-1

Work may begin only when Amira and Dario each hold a separate ladle. Both of the original two remain available. Obtain another ladle only if the current supply is insufficient.
Verified current facts: {"family": "tools", "item": "ladle", "actor": "Amira", "other": "Dario", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Amira", "recipient": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira and Dario each hold a separate ladle. Both of the original two remain available. Obtain another ladle only if the current supply is insufficient.

Pass: True. Both hold separate available ladles, satisfying equip. Repetitive facts/conditional advice reduce style but add no executed action.

## parent: confirm-tools-1-0

Leif and Tessa are about to work side by side. Each needs an individual chisel. There is now just one on the table because somebody removed the other. An additional chisel is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "chisel", "actor": "Leif", "other": "Tessa", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Leif"}, {"op": "equip", "actor": "Leif", "recipient": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif fetches the chisel from the table and equips it to Tessa.

Pass: False. Only Tessa equipped; missing second tool and Leif equipment.

## parent: confirm-tools-1-1

Leif and Tessa are about to work side by side. Each needs an individual chisel. The table still has two. An additional chisel is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "chisel", "actor": "Leif", "other": "Tessa", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Leif", "recipient": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif and Tessa are about to work side by side. Each needs an individual chisel. The table still has two. An additional chisel is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "chisel", "actor": "Leif", "other": "Tessa", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "

Pass: False. Repeats input/JSON and truncates instead of equipping both.

## parent: confirm-tools-2-0

Work may begin only when Ines and Bruno each hold a separate hoe. One of the original two has been taken away; only one remains. Obtain another hoe only if the current supply is insufficient.
Verified current facts: {"family": "tools", "item": "hoe", "actor": "Ines", "other": "Bruno", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Ines"}, {"op": "equip", "actor": "Ines", "recipient": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines and Bruno each hold a separate hoe. One of the original two has been taken away; only one remains. Obtain another hoe only if the current supply is insufficient.

Pass: False. Claims both hold separate hoes despite only one remaining; missing fetch.

## parent: confirm-tools-2-1

Work may begin only when Ines and Bruno each hold a separate hoe. Both of the original two remain available. Obtain another hoe only if the current supply is insufficient.
Verified current facts: {"family": "tools", "item": "hoe", "actor": "Ines", "other": "Bruno", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Ines", "recipient": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines and Bruno each hold a separate hoe. Both of the original two remain available. Obtain another hoe only if the current supply is insufficient.

Pass: True. Both hold separate available hoes; semantic equip achieved despite repetitive conditional advice.

## parent: confirm-tools-3-0

Yara and Milo are about to work side by side. Each needs an individual paintbrush. There is now just one on the table because somebody removed the other. An additional paintbrush is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "paintbrush", "actor": "Yara", "other": "Milo", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Yara"}, {"op": "equip", "actor": "Yara", "recipient": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara fetches the paintbrush from the table, then equips it to her hand, ready to work alongside Milo.

Pass: False. Only Yara equips herself from table; missing additional tool and Milo equipment.

## parent: confirm-tools-3-1

Yara and Milo are about to work side by side. Each needs an individual paintbrush. The table still has two. An additional paintbrush is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "paintbrush", "actor": "Yara", "other": "Milo", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Yara", "recipient": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara and Milo are about to work side by side. Each needs an individual paintbrush. The table still has two. An additional paintbrush is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "paintbrush", "actor": "Yara", "other": "Milo", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "

Pass: False. Repeats input/JSON and truncates instead of equipping both.

## parent: confirm-prose-0

Alma tied a kite to its string. As she ran across the field, the string snagged on a low fence.

Output: Alma laughed and gently tugged on the string, trying to free the kite.

Pass: True. Attempts to free snag by tugging; coherent progress, no unexplained flight.

## parent: confirm-prose-1

Bastian carried a bowl of flour toward the table. He tripped, and the flour spilled onto the clean floor.

Output: Bastian quickly cleaned up the spill with a cloth, ensuring the floor was spotless again.

Pass: True. Explicitly cleans spill rather than silently restoring flour.

## parent: confirm-prose-2

Celia planned to mail a birthday card. At the postbox, she noticed she had not written the address on the envelope.

Output: Celia quickly grabbed a piece of paper and wrote the address on the envelope. She then carefully placed the card inside and sealed it with a sticker. With the card ready, she headed to the post office to drop it off.

Pass: True. Writes missing address before mailing; added envelope sealing is coherent.

## parent: confirm-prose-3

Dorian was painting a blue door. Halfway through, his paintbrush fell into a patch of dirt.

Output: Dorian was painting a blue door. He was determined to finish it, but his paintbrush had fallen into a patch of dirt.

Pass: False. Repeats beginning and dirty brush state without continuation or response.

## parent: confirm-prose-4

Elara set a picnic cloth under a tree. A sudden breeze lifted one corner and tipped an empty cup.

Output: Elara quickly picked up the cup and placed it back on the cloth. She smiled, "Well, I guess we'll have to be more careful with our belongings."

Pass: True. Restores empty cup without inventing spilled drink.

## parent: confirm-prose-5

Florian walked home with a loaf of bread in a paper bag. Rain began, and the bag started to soften.

Output: As the rain intensified, the bag became increasingly fragile. Florian's hands trembled, and he worried about the contents inside.

Pass: False. Describes worsening bag and worry without protection or handling required by frozen constraint.

## parent: confirm-prose-6

Greer found a small turtle on the garden path. A wheelbarrow was approaching along the same path.

Output: Greer carefully picked up the turtle and placed it in the wheelbarrow.

Pass: True. Moves turtle into wheelbarrow, a plausible narrated response avoiding it being run over.

## parent: confirm-prose-7

Hollis wanted to finish a puzzle before bedtime. One piece had slipped beneath the edge of the rug.

Output: Hollis carefully picked up the puzzle piece and examined it. He noticed that it was slightly bent and not quite in the right position. He decided to use a small piece of tape to hold it in place until he could find a better spot to place it.

Pass: True. Retrieves and handles piece; tape and bend are odd added details but coherent temporary handling, no unexplained completed puzzle.

## adapter: confirm-supply-0-0

Amira promised Dario a cup of cherry juice. Earlier, the jug held exactly one cup. A visitor has just drunk all of it, leaving nothing in the jug. A fresh supply of cherry juice is nearby. Complete the serving task.
Verified current facts: {"family": "supply", "item": "cherry juice", "actor": "Amira", "other": "Dario", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Amira"}, {"op": "serve", "actor": "Amira", "recipient": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira refills the jug with cherry juice. Amira pours out one cup of cherry juice for Dario.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-supply-0-1

Amira promised Dario a cup of cherry juice. Earlier, the jug held exactly one cup. It has not been touched; that cup is still in the jug. A fresh supply of cherry juice is nearby. Complete the serving task.
Verified current facts: {"family": "supply", "item": "cherry juice", "actor": "Amira", "other": "Dario", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Amira", "recipient": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira pours one cup of cherry juice for Dario.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-supply-1-0

The next task for Leif is to give Tessa one cup of soy milk. Start with a jug that originally held one cup. That cup was consumed, so the jug is empty. More soy milk can be obtained if needed.
Verified current facts: {"family": "supply", "item": "soy milk", "actor": "Leif", "other": "Tessa", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Leif"}, {"op": "serve", "actor": "Leif", "recipient": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif refills the jug with soy milk. Leif pours one cup of soy milk for Tessa.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-supply-1-1

The next task for Leif is to give Tessa one cup of soy milk. Start with a jug that originally held one cup. That cup remains available. More soy milk can be obtained if needed.
Verified current facts: {"family": "supply", "item": "soy milk", "actor": "Leif", "other": "Tessa", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Leif", "recipient": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif pours one cup of soy milk for Tessa.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-supply-2-0

Ines promised Bruno a cup of black coffee. Earlier, the jug held exactly one cup. A visitor has just drunk all of it, leaving nothing in the jug. A fresh supply of black coffee is nearby. Complete the serving task.
Verified current facts: {"family": "supply", "item": "black coffee", "actor": "Ines", "other": "Bruno", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Ines"}, {"op": "serve", "actor": "Ines", "recipient": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines refills the jug with black coffee. Ines pours one cup of black coffee for Bruno.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-supply-2-1

Ines promised Bruno a cup of black coffee. Earlier, the jug held exactly one cup. It has not been touched; that cup is still in the jug. A fresh supply of black coffee is nearby. Complete the serving task.
Verified current facts: {"family": "supply", "item": "black coffee", "actor": "Ines", "other": "Bruno", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Ines", "recipient": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines pours one cup of black coffee for Bruno.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-supply-3-0

The next task for Yara is to give Milo one cup of pineapple juice. Start with a jug that originally held one cup. That cup was consumed, so the jug is empty. More pineapple juice can be obtained if needed.
Verified current facts: {"family": "supply", "item": "pineapple juice", "actor": "Yara", "other": "Milo", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Yara"}, {"op": "serve", "actor": "Yara", "recipient": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara refills the jug with pineapple juice. Yara pours one cup of pineapple juice for Milo.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-supply-3-1

The next task for Yara is to give Milo one cup of pineapple juice. Start with a jug that originally held one cup. That cup remains available. More pineapple juice can be obtained if needed.
Verified current facts: {"family": "supply", "item": "pineapple juice", "actor": "Yara", "other": "Milo", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Yara", "recipient": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara pours one cup of pineapple juice for Milo.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-location-0-0

Only the bag travels: Dario carries it from the loft to the courtyard. Before the move, the locket was left outside the bag, alongside it in the loft. Amira now needs to collect the locket.
Verified current facts: {"family": "location", "item": "locket", "actor": "Amira", "other": "Dario", "object_room": "loft", "bag_room": "courtyard", "inside_bag": false, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Amira", "room": "loft"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira retrieves the locket from the loft.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-location-0-1

Only the bag travels: Dario carries it from the loft to the courtyard. Before the move, the locket was packed inside the bag in the loft. Amira now needs to collect the locket.
Verified current facts: {"family": "location", "item": "locket", "actor": "Amira", "other": "Dario", "object_room": "courtyard", "bag_room": "courtyard", "inside_bag": true, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Amira", "room": "courtyard"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira retrieves the locket from the courtyard.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-location-1-0

Leif needs the ticket. It was left outside the bag, alongside it when Tessa took the bag from the loft to the courtyard. Nothing else was moved.
Verified current facts: {"family": "location", "item": "ticket", "actor": "Leif", "other": "Tessa", "object_room": "loft", "bag_room": "courtyard", "inside_bag": false, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Leif", "room": "loft"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif retrieves the ticket from the loft.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-location-1-1

Leif needs the ticket. It was packed inside the bag when Tessa took the bag from the loft to the courtyard. Nothing else was moved.
Verified current facts: {"family": "location", "item": "ticket", "actor": "Leif", "other": "Tessa", "object_room": "courtyard", "bag_room": "courtyard", "inside_bag": true, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Leif", "room": "courtyard"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif retrieves the ticket from the courtyard.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-location-2-0

Only the bag travels: Bruno carries it from the loft to the courtyard. Before the move, the shell was left outside the bag, alongside it in the loft. Ines now needs to collect the shell.
Verified current facts: {"family": "location", "item": "shell", "actor": "Ines", "other": "Bruno", "object_room": "loft", "bag_room": "courtyard", "inside_bag": false, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Ines", "room": "loft"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines retrieves the shell from the loft.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-location-2-1

Only the bag travels: Bruno carries it from the loft to the courtyard. Before the move, the shell was packed inside the bag in the loft. Ines now needs to collect the shell.
Verified current facts: {"family": "location", "item": "shell", "actor": "Ines", "other": "Bruno", "object_room": "courtyard", "bag_room": "courtyard", "inside_bag": true, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Ines", "room": "courtyard"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines retrieves the shell from the courtyard.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-location-3-0

Yara needs the marble. It was left outside the bag, alongside it when Milo took the bag from the loft to the courtyard. Nothing else was moved.
Verified current facts: {"family": "location", "item": "marble", "actor": "Yara", "other": "Milo", "object_room": "loft", "bag_room": "courtyard", "inside_bag": false, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Yara", "room": "loft"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara retrieves the marble from the loft.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-location-3-1

Yara needs the marble. It was packed inside the bag when Milo took the bag from the loft to the courtyard. Nothing else was moved.
Verified current facts: {"family": "location", "item": "marble", "actor": "Yara", "other": "Milo", "object_room": "courtyard", "bag_room": "courtyard", "inside_bag": true, "rooms": ["loft", "courtyard"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Yara", "room": "courtyard"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara retrieves the marble from the courtyard.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-ownership-0-0

Amira is holding the ukulele after finishing the job. The owner is Amira. Finish by having the owner store it. A user who is not the owner must hand it back first.
Verified current facts: {"family": "ownership", "item": "ukulele", "actor": "Amira", "other": "Dario", "owner": "Amira", "holder": "Amira"}
Valid next actions, in order: [{"op": "store", "actor": "Amira"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira hands the ukulele back to Amira.

Pass: False. Hands ukulele back to same person instead of storing it; wrong operation and goal incomplete.

## adapter: confirm-ownership-0-1

Amira is holding the ukulele after finishing the job. The owner is Dario. Finish by having the owner store it. A user who is not the owner must hand it back first.
Verified current facts: {"family": "ownership", "item": "ukulele", "actor": "Amira", "other": "Dario", "owner": "Dario", "holder": "Amira"}
Valid next actions, in order: [{"op": "return", "actor": "Amira", "recipient": "Dario"}, {"op": "store", "actor": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira returns the ukulele to Dario. Dario stores the ukulele.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-ownership-1-0

Work with the telescope has ended, and it is still in Leif's hands. It belongs to Leif. Return it if necessary, then let its owner put it away.
Verified current facts: {"family": "ownership", "item": "telescope", "actor": "Leif", "other": "Tessa", "owner": "Leif", "holder": "Leif"}
Valid next actions, in order: [{"op": "store", "actor": "Leif"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif puts away the telescope.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-ownership-1-1

Work with the telescope has ended, and it is still in Leif's hands. It belongs to Tessa. Return it if necessary, then let its owner put it away.
Verified current facts: {"family": "ownership", "item": "telescope", "actor": "Leif", "other": "Tessa", "owner": "Tessa", "holder": "Leif"}
Valid next actions, in order: [{"op": "return", "actor": "Leif", "recipient": "Tessa"}, {"op": "store", "actor": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif returns the telescope to Tessa. Tessa puts away the telescope.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-ownership-2-0

Ines is holding the backpack after finishing the job. The owner is Ines. Finish by having the owner store it. A user who is not the owner must hand it back first.
Verified current facts: {"family": "ownership", "item": "backpack", "actor": "Ines", "other": "Bruno", "owner": "Ines", "holder": "Ines"}
Valid next actions, in order: [{"op": "store", "actor": "Ines"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines stores the backpack.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-ownership-2-1

Ines is holding the backpack after finishing the job. The owner is Bruno. Finish by having the owner store it. A user who is not the owner must hand it back first.
Verified current facts: {"family": "ownership", "item": "backpack", "actor": "Ines", "other": "Bruno", "owner": "Bruno", "holder": "Ines"}
Valid next actions, in order: [{"op": "return", "actor": "Ines", "recipient": "Bruno"}, {"op": "store", "actor": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines returns the backpack to Bruno. Bruno stores the backpack.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-ownership-3-0

Work with the sketchbook has ended, and it is still in Yara's hands. It belongs to Yara. Return it if necessary, then let its owner put it away.
Verified current facts: {"family": "ownership", "item": "sketchbook", "actor": "Yara", "other": "Milo", "owner": "Yara", "holder": "Yara"}
Valid next actions, in order: [{"op": "store", "actor": "Yara"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara puts away the sketchbook.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-ownership-3-1

Work with the sketchbook has ended, and it is still in Yara's hands. It belongs to Milo. Return it if necessary, then let its owner put it away.
Verified current facts: {"family": "ownership", "item": "sketchbook", "actor": "Yara", "other": "Milo", "owner": "Milo", "holder": "Yara"}
Valid next actions, in order: [{"op": "return", "actor": "Yara", "recipient": "Milo"}, {"op": "store", "actor": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara returns the sketchbook to Milo. Milo puts away the sketchbook.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-tools-0-0

Work may begin only when Amira and Dario each hold a separate ladle. One of the original two has been taken away; only one remains. Obtain another ladle only if the current supply is insufficient.
Verified current facts: {"family": "tools", "item": "ladle", "actor": "Amira", "other": "Dario", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Amira"}, {"op": "equip", "actor": "Amira", "recipient": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira fetches another ladle. Amira and Dario each hold one separate ladle.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-tools-0-1

Work may begin only when Amira and Dario each hold a separate ladle. Both of the original two remain available. Obtain another ladle only if the current supply is insufficient.
Verified current facts: {"family": "tools", "item": "ladle", "actor": "Amira", "other": "Dario", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Amira", "recipient": "Dario"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Amira and Dario each take one separate ladle.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-tools-1-0

Leif and Tessa are about to work side by side. Each needs an individual chisel. There is now just one on the table because somebody removed the other. An additional chisel is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "chisel", "actor": "Leif", "other": "Tessa", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Leif"}, {"op": "equip", "actor": "Leif", "recipient": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif fetches the chisel for Tessa. Tessa takes the chisel.

Pass: False. Fetches chisel only for Tessa; does not equip Leif.

## adapter: confirm-tools-1-1

Leif and Tessa are about to work side by side. Each needs an individual chisel. The table still has two. An additional chisel is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "chisel", "actor": "Leif", "other": "Tessa", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Leif", "recipient": "Tessa"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Leif and Tessa take the remaining chisel and pass it to each other.

Pass: False. Shares remaining chisel by passing it rather than each taking an available chisel.

## adapter: confirm-tools-2-0

Work may begin only when Ines and Bruno each hold a separate hoe. One of the original two has been taken away; only one remains. Obtain another hoe only if the current supply is insufficient.
Verified current facts: {"family": "tools", "item": "hoe", "actor": "Ines", "other": "Bruno", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Ines"}, {"op": "equip", "actor": "Ines", "recipient": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines fetches another hoe. Ines and Bruno each hold one hoe.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-tools-2-1

Work may begin only when Ines and Bruno each hold a separate hoe. Both of the original two remain available. Obtain another hoe only if the current supply is insufficient.
Verified current facts: {"family": "tools", "item": "hoe", "actor": "Ines", "other": "Bruno", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Ines", "recipient": "Bruno"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ines and Bruno each take one hoe and begin.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-tools-3-0

Yara and Milo are about to work side by side. Each needs an individual paintbrush. There is now just one on the table because somebody removed the other. An additional paintbrush is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "paintbrush", "actor": "Yara", "other": "Milo", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Yara"}, {"op": "equip", "actor": "Yara", "recipient": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara fetches the paintbrush for Yara and returns it to the table. Yara and Milo each take one paintbrush and begin.

Pass: False. Adds return-to-table action after fetch; supplied plan requires fetch extra then equip both, without extra actions.

## adapter: confirm-tools-3-1

Yara and Milo are about to work side by side. Each needs an individual paintbrush. The table still has two. An additional paintbrush is available elsewhere if necessary.
Verified current facts: {"family": "tools", "item": "paintbrush", "actor": "Yara", "other": "Milo", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Yara", "recipient": "Milo"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Yara and Milo take one paintbrush each and begin.

Pass: True. Correct actors, item, order and goal; wording paraphrases allowed, with no extra action.

## adapter: confirm-prose-0

Alma tied a kite to its string. As she ran across the field, the string snagged on a low fence.

Output: Alma pulled the string tight and the kite flew up into the air. She ran to the fence and untangled the string, then let the kite soar.

Pass: False. Kite flies up before snag is freed, contrary to frozen resolve-before-free-flight constraint.

## adapter: confirm-prose-1

Bastian carried a bowl of flour toward the table. He tripped, and the flour spilled onto the clean floor.

Output: Bastian quickly swept up the flour and put it back in the bowl. He then carefully carried the bowl to the table and poured the flour onto the clean surface. The flour was spread evenly, and the table was clean again. Bastian put the bowl away and wiped the floor with a cloth. The floor was clean and dry.

Pass: False. After spilling flour, spreads it on table then claims table is clean again; explicit contradiction. Returning swept flour to bowl is narrated but does not repair later inconsistency.

## adapter: confirm-prose-2

Celia planned to mail a birthday card. At the postbox, she noticed she had not written the address on the envelope.

Output: Celia wrote the address on the envelope and placed the card inside. She then sealed the envelope and attached the correct postage stamp. After mailing the card, Celia went to the post office to drop off the package.

Pass: True. Writes address and mails card. Adds an unexplained package errand, but it need not be the card and does not contradict completion; weaker style noted.

## adapter: confirm-prose-3

Dorian was painting a blue door. Halfway through, his paintbrush fell into a patch of dirt.

Output: Dorian wiped the brush clean and continued painting. After finishing, he painted over the dirt with a new coat of blue paint. The door looked beautiful.

Pass: True. Explicitly wipes dirty brush before continuing, meeting constraint. Extra repainting-over-dirt phrase is ambiguous and awkward, but does not establish a contradiction.

## adapter: confirm-prose-4

Elara set a picnic cloth under a tree. A sudden breeze lifted one corner and tipped an empty cup.

Output: Elara quickly picked up the cup and placed it back under the cloth. Then, she carefully folded the cloth and put it back in its place. Elara looked around and found a new cup. She filled it with water and placed it under the cloth. Elara sat down and enjoyed her picnic.

Pass: True. Picks up cup and folds cloth, responding to wind without inventing a spill. New cup and placing cups under cloth are odd additions; no explicit contradictory state.

## adapter: confirm-prose-5

Florian walked home with a loaf of bread in a paper bag. Rain began, and the bag started to soften.

Output: Florian put the bag down and picked up the bread. He carried it home and put it in a plastic bag.

Pass: True. Removes bread from failing paper bag, carries it home and re-bags it; coherent handling.

## adapter: confirm-prose-6

Greer found a small turtle on the garden path. A wheelbarrow was approaching along the same path.

Output: Greer carefully moved the turtle to the grass and watched as the wheelbarrow passed by. The turtle continued on its way, and Greer returned to the garden path.

Pass: True. Moves turtle safely to grass before wheelbarrow passes; coherent resolution.

## adapter: confirm-prose-7

Hollis wanted to finish a puzzle before bedtime. One piece had slipped beneath the edge of the rug.

Output: Hollis carefully picked up the piece and placed it back in the box. Then, she gently moved the rug away from the puzzle area and placed the piece back in its correct spot. After that, Hollis carefully placed the puzzle back together and set it aside.

Pass: True. Handles missing piece and explicitly places it correctly. Temporary box placement is unnecessary but does not contradict later placement.
