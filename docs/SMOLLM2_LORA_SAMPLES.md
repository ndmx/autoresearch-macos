# SmolLM2 LoRA: parent and adapter outputs

## tracking 1

Nora, Leo, and Ava are in the office. Nora is carrying the hat and the book. Nora puts the hat down in the office. Nora walks to the bathroom. Leo walks to the kitchen. Nora returns to the office.
Where is the hat now? Reply with only the room name.

Expected: office

**Parent:** The office.

**Adapter:** office

## tracking 2

Nora, Leo, and Ava are in the office. Nora is carrying the hat and the book. Nora puts the hat down in the office. Nora walks to the bathroom. Leo walks to the kitchen. Nora returns to the office.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: nobody

**Parent:** Leo

**Adapter:** nobody

## tracking 3

Nora, Leo, and Ava are in the office. Nora is carrying the hat and the book. Nora walks to the bathroom. Nora puts the hat down in the bathroom. Leo walks to the kitchen. Nora returns to the office.
Where is the hat now? Reply with only the room name.

Expected: bathroom

**Parent:** The hat is in the bathroom.

**Adapter:** bathroom

## tracking 4

Nora, Leo, and Ava are in the office. Nora is carrying the hat and the book. Nora walks to the bathroom. Nora puts the hat down in the bathroom. Leo walks to the kitchen. Nora returns to the office.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: nobody

**Parent:** Leo

**Adapter:** nobody

## tracking 5

Nora, Leo, and Maya are in the garden. Nora is carrying the coin and the ball. Nora hands the coin to Leo. Leo walks to the bedroom. Maya walks to the kitchen. Nora puts the ball down in the garden.
Where is the coin now? Reply with only the room name.

Expected: bedroom

**Parent:** The coin is in the bedroom.

**Adapter:** bedroom

## tracking 6

Nora, Leo, and Maya are in the garden. Nora is carrying the coin and the ball. Nora hands the coin to Leo. Leo walks to the bedroom. Maya walks to the kitchen. Nora puts the ball down in the garden.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Leo

**Parent:** Leo

**Adapter:** Leo

## tracking 7

Nora, Leo, and Maya are in the garden. Nora is carrying the coin and the ball. Nora hands the coin to Maya. Leo walks to the bedroom. Maya walks to the kitchen. Nora puts the ball down in the garden.
Where is the coin now? Reply with only the room name.

Expected: kitchen

**Parent:** The coin is in the garden.

**Adapter:** kitchen

## tracking 8

Nora, Leo, and Maya are in the garden. Nora is carrying the coin and the ball. Nora hands the coin to Maya. Leo walks to the bedroom. Maya walks to the kitchen. Nora puts the ball down in the garden.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Maya

**Parent:** Maya

**Adapter:** Maya

## tracking 9

Ava, Sam, and Leo are in the office. Ava is carrying the key and the cup. Ava hands the key to Sam. Sam walks to the bathroom. Ava walks to the bedroom. Ava puts the cup down in the bedroom.
Where is the key now? Reply with only the room name.

Expected: bathroom

**Parent:** The key is in the bathroom.

**Adapter:** bathroom

## tracking 10

Ava, Sam, and Leo are in the office. Ava is carrying the key and the cup. Ava hands the key to Sam. Sam walks to the bathroom. Ava walks to the bedroom. Ava puts the cup down in the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Sam

**Parent:** Leo

**Adapter:** Sam

## tracking 11

Ava, Sam, and Leo are in the office. Ava is carrying the key and the cup. Ava hands the cup to Sam. Sam walks to the bathroom. Ava walks to the bedroom. Ava puts the key down in the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

**Parent:** The key is in the bedroom.

**Adapter:** bedroom

## tracking 12

Ava, Sam, and Leo are in the office. Ava is carrying the key and the cup. Ava hands the cup to Sam. Sam walks to the bathroom. Ava walks to the bedroom. Ava puts the key down in the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

**Parent:** Leo

**Adapter:** nobody

## tracking 13

Nora, Maya, and Ava are in the office. Nora is carrying the cup and the coin. Nora hands the cup to Maya. Maya walks to the kitchen. Maya puts the cup down in the kitchen. Maya returns to the office. Maya walks back to the kitchen. Maya picks up the cup. Maya walks to the bedroom.
Where is the cup now? Reply with only the room name.

Expected: bedroom

**Parent:** kitchen

**Adapter:** bedroom

## tracking 14

Nora, Maya, and Ava are in the office. Nora is carrying the cup and the coin. Nora hands the cup to Maya. Maya walks to the kitchen. Maya puts the cup down in the kitchen. Maya returns to the office. Maya walks back to the kitchen. Maya picks up the cup. Maya walks to the bedroom.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Maya

**Parent:** Maya

**Adapter:** nobody

## tracking 15

Nora, Maya, and Ava are in the office. Nora is carrying the cup and the coin. Nora hands the cup to Maya. Maya walks to the kitchen. Maya puts the cup down in the kitchen. Maya returns to the office. Maya walks back to the kitchen. Maya leaves the cup where it is. Maya walks to the bedroom.
Where is the cup now? Reply with only the room name.

Expected: kitchen

**Parent:** kitchen

**Adapter:** kitchen

## tracking 16

Nora, Maya, and Ava are in the office. Nora is carrying the cup and the coin. Nora hands the cup to Maya. Maya walks to the kitchen. Maya puts the cup down in the kitchen. Maya returns to the office. Maya walks back to the kitchen. Maya leaves the cup where it is. Maya walks to the bedroom.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

**Parent:** Maya

**Adapter:** nobody

## tracking 17

Jules, Dina, and Omar are in the den. Jules is carrying the vase and the bell. Jules puts the vase down in the den. Jules walks to the basement. Dina walks to the shed. Jules returns to the den.
Where is the vase now? Reply with only the room name.

Expected: den

**Parent:** Den

**Adapter:** den

## tracking 18

Jules, Dina, and Omar are in the den. Jules is carrying the vase and the bell. Jules puts the vase down in the den. Jules walks to the basement. Dina walks to the shed. Jules returns to the den.
Who is carrying the vase now? Reply with only the person's name, or nobody.

Expected: nobody

**Parent:** Nobody

**Adapter:** nobody

## tracking 19

Jules, Dina, and Omar are in the den. Jules is carrying the vase and the bell. Jules walks to the basement. Jules puts the vase down in the basement. Dina walks to the shed. Jules returns to the den.
Where is the vase now? Reply with only the room name.

Expected: basement

**Parent:** Basement

**Adapter:** basin

## tracking 20

Jules, Dina, and Omar are in the den. Jules is carrying the vase and the bell. Jules walks to the basement. Jules puts the vase down in the basement. Dina walks to the shed. Jules returns to the den.
Who is carrying the vase now? Reply with only the person's name, or nobody.

Expected: nobody

**Parent:** Nobody

**Adapter:** nobody

## tracking 21

Omar, Jules, and Dina are in the shed. Omar is carrying the badge and the brush. Omar hands the badge to Jules. Jules walks to the den. Dina walks to the lounge. Omar puts the brush down in the shed.
Where is the badge now? Reply with only the room name.

Expected: den

**Parent:** Den

**Adapter:** den

## tracking 22

Omar, Jules, and Dina are in the shed. Omar is carrying the badge and the brush. Omar hands the badge to Jules. Jules walks to the den. Dina walks to the lounge. Omar puts the brush down in the shed.
Who is carrying the badge now? Reply with only the person's name, or nobody.

Expected: Jules

**Parent:** Jules

**Adapter:** Jules

## tracking 23

Omar, Jules, and Dina are in the shed. Omar is carrying the badge and the brush. Omar hands the badge to Dina. Jules walks to the den. Dina walks to the lounge. Omar puts the brush down in the shed.
Where is the badge now? Reply with only the room name.

Expected: lounge

**Parent:** Den

**Adapter:** lounge

## tracking 24

Omar, Jules, and Dina are in the shed. Omar is carrying the badge and the brush. Omar hands the badge to Dina. Jules walks to the den. Dina walks to the lounge. Omar puts the brush down in the shed.
Who is carrying the badge now? Reply with only the person's name, or nobody.

Expected: Dina

**Parent:** Nobody

**Adapter:** Dina

## tracking 25

Dina, Ravi, and Esme are in the porch. Dina is carrying the vase and the brush. Dina hands the vase to Ravi. Ravi walks to the loft. Dina walks to the lounge. Dina puts the brush down in the lounge.
Where is the vase now? Reply with only the room name.

Expected: loft

**Parent:** The porch.

**Adapter:** loft

## tracking 26

Dina, Ravi, and Esme are in the porch. Dina is carrying the vase and the brush. Dina hands the vase to Ravi. Ravi walks to the loft. Dina walks to the lounge. Dina puts the brush down in the lounge.
Who is carrying the vase now? Reply with only the person's name, or nobody.

Expected: Ravi

**Parent:** Ravi

**Adapter:** Ravi

## tracking 27

Dina, Ravi, and Esme are in the porch. Dina is carrying the vase and the brush. Dina hands the brush to Ravi. Ravi walks to the loft. Dina walks to the lounge. Dina puts the vase down in the lounge.
Where is the vase now? Reply with only the room name.

Expected: lounge

**Parent:** The porch

**Adapter:** lounge

## tracking 28

Dina, Ravi, and Esme are in the porch. Dina is carrying the vase and the brush. Dina hands the brush to Ravi. Ravi walks to the loft. Dina walks to the lounge. Dina puts the vase down in the lounge.
Who is carrying the vase now? Reply with only the person's name, or nobody.

Expected: nobody

**Parent:** Ravi

**Adapter:** nobody

## tracking 29

Ravi, Jules, and Omar are in the loft. Ravi is carrying the clock and the brush. Ravi hands the clock to Jules. Jules walks to the basement. Jules puts the clock down in the basement. Jules returns to the loft. Jules walks back to the basement. Jules picks up the clock. Jules walks to the porch.
Where is the clock now? Reply with only the room name.

Expected: porch

**Parent:** Porch

**Adapter:** porch

## tracking 30

Ravi, Jules, and Omar are in the loft. Ravi is carrying the clock and the brush. Ravi hands the clock to Jules. Jules walks to the basement. Jules puts the clock down in the basement. Jules returns to the loft. Jules walks back to the basement. Jules picks up the clock. Jules walks to the porch.
Who is carrying the clock now? Reply with only the person's name, or nobody.

Expected: Jules

**Parent:** Nobody

**Adapter:** nobody

## tracking 31

Ravi, Jules, and Omar are in the loft. Ravi is carrying the clock and the brush. Ravi hands the clock to Jules. Jules walks to the basement. Jules puts the clock down in the basement. Jules returns to the loft. Jules walks back to the basement. Jules leaves the clock where it is. Jules walks to the porch.
Where is the clock now? Reply with only the room name.

Expected: basement

**Parent:** Basement

**Adapter:** basement

## tracking 32

Ravi, Jules, and Omar are in the loft. Ravi is carrying the clock and the brush. Ravi hands the clock to Jules. Jules walks to the basement. Jules puts the clock down in the basement. Jules returns to the loft. Jules walks back to the basement. Jules leaves the clock where it is. Jules walks to the porch.
Who is carrying the clock now? Reply with only the person's name, or nobody.

Expected: nobody

**Parent:** Nobody

**Adapter:** Jules

## retention 1

A little bird wanted to cross the river, but its wing was hurt.

Expected: open continuation

**Parent:** The bird flew to the wise old owl, who lived on the other side of the river. The owl listened to the bird's problem and said, "I can help you, but you must promise to be careful and not fall into the water." The bird agreed, and the owl taught it how to fly safely across the river.

**Adapter:** The little bird flew to the wise old owl for help.

## retention 2

Two friends built a small boat, but it sank when they put it in the pond.

Expected: open continuation

**Parent:** The friends were sad and decided to build a bigger boat next time.

**Adapter:** The friends were very sad and didn't know what to do. They tried to fix the boat, but it kept sinking. They decided to ask for help from a local boat-builder.

## retention 3

Nina found a seed in her pocket and decided to plant it beside the door.

Expected: open continuation

**Parent:** As the days passed, the seed grew into a beautiful flower. Nina watered it every day and made sure it had enough sunlight. The flower bloomed into a vibrant red and smelled sweet. Nina loved it so much that she decided to plant more seeds around the house.

**Adapter:** As she planted the seed beside the door, Nina felt a sense of excitement and responsibility. She had never grown anything before, but she was determined to see it through.

## retention 4

Once upon a time, a small fox found a blue box.

Expected: open continuation

**Parent:** The small fox curiously opened the blue box, and inside, he found a beautiful, shiny pearl.

**Adapter:** The small fox carefully opened the blue box, and inside, he found a beautiful, shiny pearl.

## retention 5

Mia lost her red ball in the garden. Her friend offered to help.

Expected: open continuation

**Parent:** Mia and her friend, Max, went to the garden to find the red ball. They searched high and low, but it was nowhere to be found. Max suggested they ask the garden's caretaker, Mrs. Green, for help.

**Adapter:** Mia and her friend went to the garden to find the red ball. They searched high and low, but it was nowhere to be found.

## retention 6

A rabbit promised to return a borrowed umbrella before sunset.

Expected: open continuation

**Parent:** The sun was setting, and the rabbit was still out in the garden.

**Adapter:** The rabbit promised to return the borrowed umbrella before sunset.

## retention 7

A young bear heard a strange noise outside its cave and went to investigate.

Expected: open continuation

**Parent:** The young bear cautiously stepped out of its cave, its eyes fixed on the mysterious sound. It was a low, rumbling noise, like thunder, but it seemed to be coming from the ground. The bear's curiosity was piqued, and it began to follow the sound deeper into the forest.

**Adapter:** The young bear cautiously stepped out of its cave and into the bright sunlight. It had heard a strange noise coming from outside, and it wanted to know what it was. As it looked around, it saw a group of raccoons gathered around a pile of acorns. They were busy digging and searching for the tasty nuts. The young bear watched them for a moment, then decided to join in. It began to dig and search, but the raccoons seemed to be having more luck. The

## retention 8

The rain stopped, and two children went outside to look for a rainbow.

Expected: open continuation

**Parent:** As they walked, they noticed a small, shiny object on the ground. It was a tiny, colorful bird, its feathers glistening in the sunlight. The children carefully picked it up, and the bird chirped softly. They decided to take it home and care for it.

**Adapter:** They ran around, their laughter echoing through the quiet morning air. The sun peeked through the clouds, casting a warm glow over the wet earth. The children's eyes widened as they spotted a vibrant arc of color in the distance. They ran towards it, their feet splashing in puddles.
