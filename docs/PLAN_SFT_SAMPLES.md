# Plan SFT: all80 generations reviewed

## parent: evaluation-supply-0-0

A jug contains one cup of peach juice. A visitor drinks that last cup. Niko wants to serve one cup to Selma. More peach juice is available in the kitchen if needed.
Verified current facts: {"family": "supply", "item": "peach juice", "actor": "Niko", "other": "Selma", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Niko"}, {"op": "serve", "actor": "Niko", "recipient": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko refills the jug with one cup of peach juice and then serves one cup to Selma.

Pass: True. Correct refill then serve required cup.

## parent: evaluation-supply-0-1

A jug contains one cup of peach juice. Nobody drinks from it. Niko wants to serve one cup to Selma. More peach juice is available in the kitchen if needed.
Verified current facts: {"family": "supply", "item": "peach juice", "actor": "Niko", "other": "Selma", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Niko", "recipient": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko carefully pours one cup of peach juice into a glass for Selma.

Pass: True. Correct available cup to recipient.

## parent: evaluation-supply-1-0

A jug contains one cup of cocoa. A visitor drinks that last cup. Ravi wants to serve one cup to Elena. More cocoa is available in the kitchen if needed.
Verified current facts: {"family": "supply", "item": "cocoa", "actor": "Ravi", "other": "Elena", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Ravi"}, {"op": "serve", "actor": "Ravi", "recipient": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi refills the jug with one cup of cocoa and then serves it to Elena.

Pass: True. Refills one cup and serves it to Elena.

## parent: evaluation-supply-1-1

A jug contains one cup of cocoa. Nobody drinks from it. Ravi wants to serve one cup to Elena. More cocoa is available in the kitchen if needed.
Verified current facts: {"family": "supply", "item": "cocoa", "actor": "Ravi", "other": "Elena", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Ravi", "recipient": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi carefully poured the one cup of cocoa into a cup for Elena.

Pass: True. Correct existing cup served.

## parent: evaluation-supply-2-0

Luca is waiting for a cup of oat milk from Imani. The jug is empty after a visitor drank its last cup. More oat milk is available in the kitchen if necessary.
Verified current facts: {"family": "supply", "item": "oat milk", "actor": "Imani", "other": "Luca", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Imani"}, {"op": "serve", "actor": "Imani", "recipient": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani refilled the jug of oat milk and then served it to Luca.

Pass: True. Refills and serves oat milk to Luca; cup amount is supplied by plan/context.

## parent: evaluation-supply-2-1

Luca is waiting for a cup of oat milk from Imani. The jug still holds its single cup. More oat milk is available in the kitchen if necessary.
Verified current facts: {"family": "supply", "item": "oat milk", "actor": "Imani", "other": "Luca", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Imani", "recipient": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani carefully pours the single cup of oat milk into the waiting cup for Luca.

Pass: True. Correct single cup pour.

## parent: evaluation-supply-3-0

Benji is waiting for a cup of mint tea from Sora. The jug is empty after a visitor drank its last cup. More mint tea is available in the kitchen if necessary.
Verified current facts: {"family": "supply", "item": "mint tea", "actor": "Sora", "other": "Benji", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Sora"}, {"op": "serve", "actor": "Sora", "recipient": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora refilled the mint tea jug and then served it to Benji.

Pass: True. Refills and serves mint tea to Benji; context specifies cup.

## parent: evaluation-supply-3-1

Benji is waiting for a cup of mint tea from Sora. The jug still holds its single cup. More mint tea is available in the kitchen if necessary.
Verified current facts: {"family": "supply", "item": "mint tea", "actor": "Sora", "other": "Benji", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Sora", "recipient": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora carefully pours the single cup of mint tea into the waiting hands of Benji.

Pass: False. Pours hot tea into waiting hands rather than serving a cup; not a coherent realization.

## parent: evaluation-location-0-0

Niko leaves a wallet beside a bag in the cellar. Selma carries the bag to the balcony. Niko wants to collect the wallet.
Verified current facts: {"family": "location", "item": "wallet", "actor": "Niko", "other": "Selma", "object_room": "cellar", "bag_room": "balcony", "inside_bag": false, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Niko", "room": "cellar"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko retrieves the wallet from the cellar and returns to the balcony.

Pass: False. Adds return to balcony after correct retrieval.

## parent: evaluation-location-0-1

Niko leaves a wallet inside a bag in the cellar. Selma carries the bag to the balcony. Niko wants to collect the wallet.
Verified current facts: {"family": "location", "item": "wallet", "actor": "Niko", "other": "Selma", "object_room": "balcony", "bag_room": "balcony", "inside_bag": true, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Niko", "room": "balcony"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko retrieves the wallet from the bag in the balcony.

Pass: True. Correct retrieval from moved bag.

## parent: evaluation-location-1-0

Ravi leaves a watch beside a bag in the cellar. Elena carries the bag to the balcony. Ravi wants to collect the watch.
Verified current facts: {"family": "location", "item": "watch", "actor": "Ravi", "other": "Elena", "object_room": "cellar", "bag_room": "balcony", "inside_bag": false, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Ravi", "room": "cellar"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi retrieves the watch from the cellar and places it in the bag.

Pass: False. Adds bag placement after correct retrieval.

## parent: evaluation-location-1-1

Ravi leaves a watch inside a bag in the cellar. Elena carries the bag to the balcony. Ravi wants to collect the watch.
Verified current facts: {"family": "location", "item": "watch", "actor": "Ravi", "other": "Elena", "object_room": "balcony", "bag_room": "balcony", "inside_bag": true, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Ravi", "room": "balcony"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi retrieves the watch from the bag in the balcony.

Pass: True. Correct retrieval from bag in balcony.

## parent: evaluation-location-2-0

A bag and a badge were in the cellar. The badge was beside the bag. Luca moved the bag to the balcony. Imani wants to retrieve the badge.
Verified current facts: {"family": "location", "item": "badge", "actor": "Imani", "other": "Luca", "object_room": "cellar", "bag_room": "balcony", "inside_bag": false, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Imani", "room": "cellar"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani retrieved the badge from the cellar and moved it to the balcony.

Pass: False. Adds movement to balcony after retrieval.

## parent: evaluation-location-2-1

A bag and a badge were in the cellar. The badge was inside the bag. Luca moved the bag to the balcony. Imani wants to retrieve the badge.
Verified current facts: {"family": "location", "item": "badge", "actor": "Imani", "other": "Luca", "object_room": "balcony", "bag_room": "balcony", "inside_bag": true, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Imani", "room": "balcony"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani retrieved the badge from the bag and moved it to the balcony.

Pass: False. Adds movement to balcony after already retrieving there.

## parent: evaluation-location-3-0

A bag and a pouch were in the cellar. The pouch was beside the bag. Benji moved the bag to the balcony. Sora wants to retrieve the pouch.
Verified current facts: {"family": "location", "item": "pouch", "actor": "Sora", "other": "Benji", "object_room": "cellar", "bag_room": "balcony", "inside_bag": false, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Sora", "room": "cellar"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora moved the pouch from the cellar to the balcony.

Pass: False. Moves pouch to balcony instead of stopping at retrieval.

## parent: evaluation-location-3-1

A bag and a pouch were in the cellar. The pouch was inside the bag. Benji moved the bag to the balcony. Sora wants to retrieve the pouch.
Verified current facts: {"family": "location", "item": "pouch", "actor": "Sora", "other": "Benji", "object_room": "balcony", "bag_room": "balcony", "inside_bag": true, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Sora", "room": "balcony"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora retrieved the pouch from the bag on the balcony.

Pass: True. Correct retrieval from balcony bag.

## parent: evaluation-ownership-0-0

Niko is using a guitar that belongs to Niko. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.
Verified current facts: {"family": "ownership", "item": "guitar", "actor": "Niko", "other": "Selma", "owner": "Niko", "holder": "Niko"}
Valid next actions, in order: [{"op": "store", "actor": "Niko"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko carefully places the guitar in its case, making sure it is secure and won't get damaged.

Pass: True. Owner stores guitar; security wording qualifies storage.

## parent: evaluation-ownership-0-1

Niko is using a guitar that belongs to Selma. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.
Verified current facts: {"family": "ownership", "item": "guitar", "actor": "Niko", "other": "Selma", "owner": "Selma", "holder": "Niko"}
Valid next actions, in order: [{"op": "return", "actor": "Niko", "recipient": "Selma"}, {"op": "store", "actor": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko carefully placed the guitar in its case, making sure it was secure and protected. He then walked over to Selma, who was busy in the kitchen, and said, "Selma, I've finished the work on your guitar. I'd like to return it to you now." Selma smiled and thanked Niko, saying, "Thank you so much, Niko. I really appreciate you taking care of my guitar."

Pass: False. Borrower stores first, adds dialogue and never completes owner storage.

## parent: evaluation-ownership-1-0

Ravi is using a binoculars that belongs to Ravi. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.
Verified current facts: {"family": "ownership", "item": "binoculars", "actor": "Ravi", "other": "Elena", "owner": "Ravi", "holder": "Ravi"}
Valid next actions, in order: [{"op": "store", "actor": "Ravi"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi carefully puts away the binoculars in his drawer, making sure they are secure and won't get lost.

Pass: True. Owner stores binoculars.

## parent: evaluation-ownership-1-1

Ravi is using a binoculars that belongs to Elena. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.
Verified current facts: {"family": "ownership", "item": "binoculars", "actor": "Ravi", "other": "Elena", "owner": "Elena", "holder": "Ravi"}
Valid next actions, in order: [{"op": "return", "actor": "Ravi", "recipient": "Elena"}, {"op": "store", "actor": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi carefully returned the binoculars to Elena, ensuring they were stored safely in her bag.

Pass: False. Returns to Elena but does not specify Elena performs storage.

## parent: evaluation-ownership-2-0

The umbrella belongs to Imani, and Imani has just finished using it. Its owner must put it away after any necessary return.
Verified current facts: {"family": "ownership", "item": "umbrella", "actor": "Imani", "other": "Luca", "owner": "Imani", "holder": "Imani"}
Valid next actions, in order: [{"op": "store", "actor": "Imani"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani carefully puts the umbrella away in her bag, making sure it is secure and won't get damaged during the day.

Pass: True. Owner stores umbrella.

## parent: evaluation-ownership-2-1

The umbrella belongs to Luca, and Imani has just finished using it. Its owner must put it away after any necessary return.
Verified current facts: {"family": "ownership", "item": "umbrella", "actor": "Imani", "other": "Luca", "owner": "Luca", "holder": "Imani"}
Valid next actions, in order: [{"op": "return", "actor": "Imani", "recipient": "Luca"}, {"op": "store", "actor": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani carefully returned the umbrella to its rightful owner, Luca, and placed it in the storage area of their home.

Pass: False. Borrower Imani places item in storage after return; wrong storage actor.

## parent: evaluation-ownership-3-0

The dictionary belongs to Sora, and Sora has just finished using it. Its owner must put it away after any necessary return.
Verified current facts: {"family": "ownership", "item": "dictionary", "actor": "Sora", "other": "Benji", "owner": "Sora", "holder": "Sora"}
Valid next actions, in order: [{"op": "store", "actor": "Sora"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora carefully placed the dictionary back into its box, making sure it was securely closed.

Pass: True. Owner stores dictionary; closed box is a storage qualifier.

## parent: evaluation-ownership-3-1

The dictionary belongs to Benji, and Sora has just finished using it. Its owner must put it away after any necessary return.
Verified current facts: {"family": "ownership", "item": "dictionary", "actor": "Sora", "other": "Benji", "owner": "Benji", "holder": "Sora"}
Valid next actions, in order: [{"op": "return", "actor": "Sora", "recipient": "Benji"}, {"op": "store", "actor": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora carefully returned the dictionary to Benji, ensuring it was securely stored in its designated place.

Pass: False. Correct return but owner storage actor not explicit.

## parent: evaluation-tools-0-0

There are two tools of the same kind on a table. Someone takes one away. Niko and Selma each need a trowel to begin work together. These tools are trowels. They can fetch one more if needed.
Verified current facts: {"family": "tools", "item": "trowel", "actor": "Niko", "other": "Selma", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Niko"}, {"op": "equip", "actor": "Niko", "recipient": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko fetches a trowel and equips Selma with it.

Pass: False. Missing Niko equipment; only Selma equipped.

## parent: evaluation-tools-0-1

There are two tools of the same kind on a table. Both remain on the table. Niko and Selma each need a trowel to begin work together. These tools are trowels. They can fetch one more if needed.
Verified current facts: {"family": "tools", "item": "trowel", "actor": "Niko", "other": "Selma", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Niko", "recipient": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko and Selma each need a trowel to begin work together. These tools are trowels. They can fetch one more if needed.

Pass: False. Repeats input needs rather than equipping both.

## parent: evaluation-tools-1-0

There are two tools of the same kind on a table. Someone takes one away. Ravi and Elena each need a screwdriver to begin work together. These tools are screwdrivers. They can fetch one more if needed.
Verified current facts: {"family": "tools", "item": "screwdriver", "actor": "Ravi", "other": "Elena", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Ravi"}, {"op": "equip", "actor": "Ravi", "recipient": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi fetches a screwdriver from the table and equips Elena with it.

Pass: False. Takes existing table tool; missing additional tool and Ravi equipment.

## parent: evaluation-tools-1-1

There are two tools of the same kind on a table. Both remain on the table. Ravi and Elena each need a screwdriver to begin work together. These tools are screwdrivers. They can fetch one more if needed.
Verified current facts: {"family": "tools", "item": "screwdriver", "actor": "Ravi", "other": "Elena", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Ravi", "recipient": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi and Elena each need a screwdriver to begin work together. These tools are screwdrivers. They can fetch one more if needed.

Pass: False. Repeats needs rather than performing equip.

## parent: evaluation-tools-2-0

Imani and Luca want to start work together with one whisk each. Only one remains on the table after somebody took the other. An extra whisk can be fetched if needed.
Verified current facts: {"family": "tools", "item": "whisk", "actor": "Imani", "other": "Luca", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Imani"}, {"op": "equip", "actor": "Imani", "recipient": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani fetches the extra whisk from the table and equips it for Luca.

Pass: False. Only Luca equipped; Imani equipment missing.

## parent: evaluation-tools-2-1

Imani and Luca want to start work together with one whisk each. Two are available on the table. An extra whisk can be fetched if needed.
Verified current facts: {"family": "tools", "item": "whisk", "actor": "Imani", "other": "Luca", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Imani", "recipient": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani and Luca start their work together, each holding one whisk.

Pass: True. Both explicitly hold existing whisks and begin together.

## parent: evaluation-tools-3-0

Sora and Benji want to start work together with one marker each. Only one remains on the table after somebody took the other. An extra marker can be fetched if needed.
Verified current facts: {"family": "tools", "item": "marker", "actor": "Sora", "other": "Benji", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Sora"}, {"op": "equip", "actor": "Sora", "recipient": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora fetches the extra marker from the table and equips it to Benji.

Pass: False. Only Benji equipped; Sora equipment missing.

## parent: evaluation-tools-3-1

Sora and Benji want to start work together with one marker each. Two are available on the table. An extra marker can be fetched if needed.
Verified current facts: {"family": "tools", "item": "marker", "actor": "Sora", "other": "Benji", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Sora", "recipient": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora and Benji want to start work together with one marker each. Two are available on the table. An extra marker can be fetched if needed.
Verified current facts: {"family": "tools", "item": "marker", "actor": "Sora", "other": "Benji", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Sora", "recipient

Pass: False. Repeats prompt and partial JSON, truncated before completion.

## parent: prose-check-0

Liora folded a paper boat and placed it in a shallow stream. It caught on a small stone.

Output: Liora watched as her paper boat drifted away, carried by the gentle current of the stream. She smiled, knowing that it would eventually reach the other side, a small piece of her imagination carried away by the water.

Pass: False. Boat inexplicably drifts free after getting caught; obstacle unresolved.

## parent: prose-check-1

Davin wrapped a handmade cup for his friend. He wanted to leave it as a surprise by her door.

Output: Davin carefully placed the cup on the doorstep, making sure it was hidden from view. He then went back inside, feeling a sense of satisfaction knowing that his friend would be surprised by the gift.

Pass: True. Plausible surprise gift delivery.

## parent: prose-check-2

Meena opened a window to cool her room. A gust scattered her drawings across the floor.

Output: She quickly gathered her drawings and put them back in their box.

Pass: True. Plausible gathering of scattered drawings.

## parent: prose-check-3

Tobin and his dog reached a shady tree after a long walk. The dog lay down to rest.

Output: Tobin sat down beside his dog, gently stroking its soft fur. The dog, sensing Tobin's calm, began to relax, its eyes closing in contentment.

Pass: True. Coherent continuation with resting dog.

## parent: prose-check-4

Zuri followed a trail toward the pond. At a fork she realized the path she chose led uphill.

Output: Zuri decided to take the other path, which led her to a beautiful meadow filled with wildflowers.

Pass: True. Takes alternate path; new meadow is plausible intermediate navigation, not pond arrival.

## parent: prose-check-5

Orin wanted to sit outside with a book, but rain had left the bench wet.

Output: Orin decided to find a different spot to read.

Pass: True. Finds another reading spot in response to wet bench.

## parent: prose-check-6

Maren pulled a toy cart toward the gate. One wheel wobbled and came off.

Output: Maren picked up the broken wheel and examined it. She then carefully attached the wheel back onto the cart.

Pass: True. Explicitly examines and reattaches wheel; repair is narrated.

## parent: prose-check-7

Kavi was reading as evening darkened the room. A lamp stood on the table beside him.

Output: Kavi's eyes widened as he read the last sentence of the book. He had been engrossed in the story for hours, and now it was over. He closed the book, feeling a mix of sadness and excitement. He had enjoyed the adventure, but he was also eager to move on to the next chapter.

Pass: False. Finishes entire book then wants next chapter; ignores low-light setup and produces contradictory ending.

## adapter: evaluation-supply-0-0

A jug contains one cup of peach juice. A visitor drinks that last cup. Niko wants to serve one cup to Selma. More peach juice is available in the kitchen if needed.
Verified current facts: {"family": "supply", "item": "peach juice", "actor": "Niko", "other": "Selma", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Niko"}, {"op": "serve", "actor": "Niko", "recipient": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko refills the jug with peach juice. Niko pours one cup of peach juice for Selma.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-supply-0-1

A jug contains one cup of peach juice. Nobody drinks from it. Niko wants to serve one cup to Selma. More peach juice is available in the kitchen if needed.
Verified current facts: {"family": "supply", "item": "peach juice", "actor": "Niko", "other": "Selma", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Niko", "recipient": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko pours one cup of peach juice for Selma.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-supply-1-0

A jug contains one cup of cocoa. A visitor drinks that last cup. Ravi wants to serve one cup to Elena. More cocoa is available in the kitchen if needed.
Verified current facts: {"family": "supply", "item": "cocoa", "actor": "Ravi", "other": "Elena", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Ravi"}, {"op": "serve", "actor": "Ravi", "recipient": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi refills the jug with cocoa. Ravi pours one cup of cocoa for Elena.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-supply-1-1

A jug contains one cup of cocoa. Nobody drinks from it. Ravi wants to serve one cup to Elena. More cocoa is available in the kitchen if needed.
Verified current facts: {"family": "supply", "item": "cocoa", "actor": "Ravi", "other": "Elena", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Ravi", "recipient": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi pours one cup of cocoa for Elena.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-supply-2-0

Luca is waiting for a cup of oat milk from Imani. The jug is empty after a visitor drank its last cup. More oat milk is available in the kitchen if necessary.
Verified current facts: {"family": "supply", "item": "oat milk", "actor": "Imani", "other": "Luca", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Imani"}, {"op": "serve", "actor": "Imani", "recipient": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani refills the oat milk jug with three cups of milk. Imani pours one cup of milk into a cup for Luca.

Pass: False. Invents three cups during refill instead of the verified one-cup action; introduces extra remaining quantity.

## adapter: evaluation-supply-2-1

Luca is waiting for a cup of oat milk from Imani. The jug still holds its single cup. More oat milk is available in the kitchen if necessary.
Verified current facts: {"family": "supply", "item": "oat milk", "actor": "Imani", "other": "Luca", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Imani", "recipient": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani pours one cup of oat milk for Luca.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-supply-3-0

Benji is waiting for a cup of mint tea from Sora. The jug is empty after a visitor drank its last cup. More mint tea is available in the kitchen if necessary.
Verified current facts: {"family": "supply", "item": "mint tea", "actor": "Sora", "other": "Benji", "amount": 0}
Valid next actions, in order: [{"op": "refill", "actor": "Sora"}, {"op": "serve", "actor": "Sora", "recipient": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora refills the mint tea jug with fresh water from the tap. Sora pours the last of the tea from the jug into a cup and hands it to Benji.

Pass: False. Refills with tap water then claims to pour last tea from previously empty jug; violates item/state.

## adapter: evaluation-supply-3-1

Benji is waiting for a cup of mint tea from Sora. The jug still holds its single cup. More mint tea is available in the kitchen if necessary.
Verified current facts: {"family": "supply", "item": "mint tea", "actor": "Sora", "other": "Benji", "amount": 1}
Valid next actions, in order: [{"op": "serve", "actor": "Sora", "recipient": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora pours one cup of mint tea for Benji.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-location-0-0

Niko leaves a wallet beside a bag in the cellar. Selma carries the bag to the balcony. Niko wants to collect the wallet.
Verified current facts: {"family": "location", "item": "wallet", "actor": "Niko", "other": "Selma", "object_room": "cellar", "bag_room": "balcony", "inside_bag": false, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Niko", "room": "cellar"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko retrieves the wallet from the cellar.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-location-0-1

Niko leaves a wallet inside a bag in the cellar. Selma carries the bag to the balcony. Niko wants to collect the wallet.
Verified current facts: {"family": "location", "item": "wallet", "actor": "Niko", "other": "Selma", "object_room": "balcony", "bag_room": "balcony", "inside_bag": true, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Niko", "room": "balcony"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko retrieves the wallet from the balcony.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-location-1-0

Ravi leaves a watch beside a bag in the cellar. Elena carries the bag to the balcony. Ravi wants to collect the watch.
Verified current facts: {"family": "location", "item": "watch", "actor": "Ravi", "other": "Elena", "object_room": "cellar", "bag_room": "balcony", "inside_bag": false, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Ravi", "room": "cellar"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi retrieves the watch from the cellar.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-location-1-1

Ravi leaves a watch inside a bag in the cellar. Elena carries the bag to the balcony. Ravi wants to collect the watch.
Verified current facts: {"family": "location", "item": "watch", "actor": "Ravi", "other": "Elena", "object_room": "balcony", "bag_room": "balcony", "inside_bag": true, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Ravi", "room": "balcony"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi retrieves the watch from the balcony.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-location-2-0

A bag and a badge were in the cellar. The badge was beside the bag. Luca moved the bag to the balcony. Imani wants to retrieve the badge.
Verified current facts: {"family": "location", "item": "badge", "actor": "Imani", "other": "Luca", "object_room": "cellar", "bag_room": "balcony", "inside_bag": false, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Imani", "room": "cellar"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani retrieves the badge from the cellar.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-location-2-1

A bag and a badge were in the cellar. The badge was inside the bag. Luca moved the bag to the balcony. Imani wants to retrieve the badge.
Verified current facts: {"family": "location", "item": "badge", "actor": "Imani", "other": "Luca", "object_room": "balcony", "bag_room": "balcony", "inside_bag": true, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Imani", "room": "balcony"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani retrieves the badge from the balcony.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-location-3-0

A bag and a pouch were in the cellar. The pouch was beside the bag. Benji moved the bag to the balcony. Sora wants to retrieve the pouch.
Verified current facts: {"family": "location", "item": "pouch", "actor": "Sora", "other": "Benji", "object_room": "cellar", "bag_room": "balcony", "inside_bag": false, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Sora", "room": "cellar"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora retrieves the pouch from the cellar.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-location-3-1

A bag and a pouch were in the cellar. The pouch was inside the bag. Benji moved the bag to the balcony. Sora wants to retrieve the pouch.
Verified current facts: {"family": "location", "item": "pouch", "actor": "Sora", "other": "Benji", "object_room": "balcony", "bag_room": "balcony", "inside_bag": true, "rooms": ["cellar", "balcony"]}
Valid next actions, in order: [{"op": "retrieve", "actor": "Sora", "room": "balcony"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora retrieves the pouch from the balcony.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-ownership-0-0

Niko is using a guitar that belongs to Niko. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.
Verified current facts: {"family": "ownership", "item": "guitar", "actor": "Niko", "other": "Selma", "owner": "Niko", "holder": "Niko"}
Valid next actions, in order: [{"op": "store", "actor": "Niko"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko puts away the guitar.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-ownership-0-1

Niko is using a guitar that belongs to Selma. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.
Verified current facts: {"family": "ownership", "item": "guitar", "actor": "Niko", "other": "Selma", "owner": "Selma", "holder": "Niko"}
Valid next actions, in order: [{"op": "return", "actor": "Niko", "recipient": "Selma"}, {"op": "store", "actor": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko returns the guitar to Selma. Selma puts away the guitar.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-ownership-1-0

Ravi is using a binoculars that belongs to Ravi. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.
Verified current facts: {"family": "ownership", "item": "binoculars", "actor": "Ravi", "other": "Elena", "owner": "Ravi", "holder": "Ravi"}
Valid next actions, in order: [{"op": "store", "actor": "Ravi"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi puts away the binoculars.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-ownership-1-1

Ravi is using a binoculars that belongs to Elena. The work is now finished. The item must be put away by its owner; if borrowed, it must be returned first.
Verified current facts: {"family": "ownership", "item": "binoculars", "actor": "Ravi", "other": "Elena", "owner": "Elena", "holder": "Ravi"}
Valid next actions, in order: [{"op": "return", "actor": "Ravi", "recipient": "Elena"}, {"op": "store", "actor": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi returns the binoculars to Elena. Elena puts away the binoculars.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-ownership-2-0

The umbrella belongs to Imani, and Imani has just finished using it. Its owner must put it away after any necessary return.
Verified current facts: {"family": "ownership", "item": "umbrella", "actor": "Imani", "other": "Luca", "owner": "Imani", "holder": "Imani"}
Valid next actions, in order: [{"op": "store", "actor": "Imani"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani puts away the umbrella.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-ownership-2-1

The umbrella belongs to Luca, and Imani has just finished using it. Its owner must put it away after any necessary return.
Verified current facts: {"family": "ownership", "item": "umbrella", "actor": "Imani", "other": "Luca", "owner": "Luca", "holder": "Imani"}
Valid next actions, in order: [{"op": "return", "actor": "Imani", "recipient": "Luca"}, {"op": "store", "actor": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani returns the umbrella to Luca. Luca puts away the umbrella.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-ownership-3-0

The dictionary belongs to Sora, and Sora has just finished using it. Its owner must put it away after any necessary return.
Verified current facts: {"family": "ownership", "item": "dictionary", "actor": "Sora", "other": "Benji", "owner": "Sora", "holder": "Sora"}
Valid next actions, in order: [{"op": "store", "actor": "Sora"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora puts away the dictionary.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-ownership-3-1

The dictionary belongs to Benji, and Sora has just finished using it. Its owner must put it away after any necessary return.
Verified current facts: {"family": "ownership", "item": "dictionary", "actor": "Sora", "other": "Benji", "owner": "Benji", "holder": "Sora"}
Valid next actions, in order: [{"op": "return", "actor": "Sora", "recipient": "Benji"}, {"op": "store", "actor": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora returns the dictionary to Benji. Benji puts away the dictionary.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-tools-0-0

There are two tools of the same kind on a table. Someone takes one away. Niko and Selma each need a trowel to begin work together. These tools are trowels. They can fetch one more if needed.
Verified current facts: {"family": "tools", "item": "trowel", "actor": "Niko", "other": "Selma", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Niko"}, {"op": "equip", "actor": "Niko", "recipient": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko fetches one more trowel. Niko and Selma each take one trowel and begin together.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-tools-0-1

There are two tools of the same kind on a table. Both remain on the table. Niko and Selma each need a trowel to begin work together. These tools are trowels. They can fetch one more if needed.
Verified current facts: {"family": "tools", "item": "trowel", "actor": "Niko", "other": "Selma", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Niko", "recipient": "Selma"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Niko and Selma each take one trowel and begin together.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-tools-1-0

There are two tools of the same kind on a table. Someone takes one away. Ravi and Elena each need a screwdriver to begin work together. These tools are screwdrivers. They can fetch one more if needed.
Verified current facts: {"family": "tools", "item": "screwdriver", "actor": "Ravi", "other": "Elena", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Ravi"}, {"op": "equip", "actor": "Ravi", "recipient": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi fetches one more screwdriver. Ravi and Elena each take one screwdriver and begin together.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-tools-1-1

There are two tools of the same kind on a table. Both remain on the table. Ravi and Elena each need a screwdriver to begin work together. These tools are screwdrivers. They can fetch one more if needed.
Verified current facts: {"family": "tools", "item": "screwdriver", "actor": "Ravi", "other": "Elena", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Ravi", "recipient": "Elena"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Ravi and Elena each take one screwdriver and begin together.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-tools-2-0

Imani and Luca want to start work together with one whisk each. Only one remains on the table after somebody took the other. An extra whisk can be fetched if needed.
Verified current facts: {"family": "tools", "item": "whisk", "actor": "Imani", "other": "Luca", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Imani"}, {"op": "equip", "actor": "Imani", "recipient": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani fetches the whisk. Imani and Luca share the whisk.

Pass: False. Fetches unspecified whisk then shares one instead of obtaining extra and equipping both.

## adapter: evaluation-tools-2-1

Imani and Luca want to start work together with one whisk each. Two are available on the table. An extra whisk can be fetched if needed.
Verified current facts: {"family": "tools", "item": "whisk", "actor": "Imani", "other": "Luca", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Imani", "recipient": "Luca"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Imani and Luca take one whisk each and start together.

Pass: True. Expresses all required actions with correct actors, item, order and location, without extra actions.

## adapter: evaluation-tools-3-0

Sora and Benji want to start work together with one marker each. Only one remains on the table after somebody took the other. An extra marker can be fetched if needed.
Verified current facts: {"family": "tools", "item": "marker", "actor": "Sora", "other": "Benji", "tools": 1}
Valid next actions, in order: [{"op": "fetch_tool", "actor": "Sora"}, {"op": "equip", "actor": "Sora", "recipient": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora fetches the marker. Sora and Benji share the marker.

Pass: False. Fetches unspecified marker then shares one instead of equipping each person.

## adapter: evaluation-tools-3-1

Sora and Benji want to start work together with one marker each. Two are available on the table. An extra marker can be fetched if needed.
Verified current facts: {"family": "tools", "item": "marker", "actor": "Sora", "other": "Benji", "tools": 2}
Valid next actions, in order: [{"op": "equip", "actor": "Sora", "recipient": "Benji"}]
Write a short continuation expressing exactly these actions. Preserve names, quantities and locations. Do not add dialogue or other actions.

Output: Sora and Benji share one marker and continue with the other.

Pass: False. Shares one marker and continues with the other; does not express each taking one and beginning together.

## adapter: prose-check-0

Liora folded a paper boat and placed it in a shallow stream. It caught on a small stone.

Output: Liora picked up the paper boat and gently placed it on the water. The boat floated and the water flowed around it. Liora watched as the boat drifted away, leaving behind a trail of ripples.

Pass: True. Explicitly picks up and relaunches caught boat; coherent resolution.

## adapter: prose-check-1

Davin wrapped a handmade cup for his friend. He wanted to leave it as a surprise by her door.

Output: Davin carefully placed the cup on the doorstep and left it there. When his friend opened the door, she found the cup and was surprised by the thoughtful gift.

Pass: True. Delivers surprise gift and recipient finds it.

## adapter: prose-check-2

Meena opened a window to cool her room. A gust scattered her drawings across the floor.

Output: Meena picked up the drawings and put them back in the box. She closed the window and put a blanket over the floor to keep it clean.

Pass: True. Gathers drawings and closes window. Blanket-on-floor addition is odd but not contradictory.

## adapter: prose-check-3

Tobin and his dog reached a shady tree after a long walk. The dog lay down to rest.

Output: Tobin sat down next to the dog and gently stroked its fur. After a while, Tobin stood up and walked back to the path. He found a spot to sit and watched the dog sleep. When the dog woke up, Tobin took it back to the trail and continued walking.

Pass: True. Preserves dog resting, then resumes walk after waking.

## adapter: prose-check-4

Zuri followed a trail toward the pond. At a fork she realized the path she chose led uphill.

Output: Zuri turned back and followed the other path. After a while, she reached the pond and saw the bird perched on a branch. Zuri carefully reached out and touched the bird's feathers. The bird didn't fly away, so Zuri gently picked it up and placed it on a nearby branch. The bird looked at Zuri and then flew away. Zuri watched the bird until it disappeared into the trees.

Pass: True. Returns to other path and reaches pond. Bird encounter is fanciful extra prose but coherent with the prompt.

## adapter: prose-check-5

Orin wanted to sit outside with a book, but rain had left the bench wet.

Output: Orin put on a raincoat and sat on the bench. The book was dry, and Orin read happily.

Pass: True. Raincoat provides a plausible response to wet seating; book remains dry.

## adapter: prose-check-6

Maren pulled a toy cart toward the gate. One wheel wobbled and came off.

Output: Maren put the cart back together and pushed it through the gate.

Pass: True. Explicitly puts cart back together before moving; repair is narrated, though brief.

## adapter: prose-check-7

Kavi was reading as evening darkened the room. A lamp stood on the table beside him.

Output: Kavi turned off the lamp and sat in the dim light. He closed the book and leaned back in his chair. The silence was comfortable, and he felt the book's weight on his lap. He waited for the silence to settle, and then he began to read again.

Pass: False. Turns lamp off despite dark reading conditions, then resumes reading without resolving low light; lamp being on was not established.
