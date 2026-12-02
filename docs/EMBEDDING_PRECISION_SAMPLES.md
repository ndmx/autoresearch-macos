# All embedding-precision story samples

Run `embedding-precision-20260925T183552Z-89c863`. [Protocol/results](EMBEDDING_PRECISION.md). All64 outputs included.

Review scores: grammar / coherence / premise, each0–2.

## bf16-42 · prompt 1

Once upon a time, a small fox found a blue box.

>  The fox was very happy and wanted to show it to his friends. He thought it would be fun to play with the box.
> One day, the fox went to the park to play. He saw a big tree and wanted to climb it. He climbed up and up, but he could not reach the top. He felt sad and did not know what to do.
> Then, a little bird came

Review: 2 / 1 / 0. Tree-climbing problem and arriving bird form local sequence but box is abandoned.

## bf16-42 · prompt 2

Mia lost her red ball in the garden. Her friend offered to help.

>  She was so excited to see the ball and asked her to come over.
> "What is it, Mia?" asked her mom.
> "It's a ball," her mom said.
> "It's a ball, but it's not a ball. It's a ball that can bounce very high," her mom said.
> So, Mia and her mom went to the park and saw a big tree. They were so happy that they started to play

Review: 2 / 0 / 0. Mother asks and answers herself and contradicts ball identity; lost-ball search replaced by park.

## bf16-42 · prompt 3

The rain stopped, and two children went outside to look for a rainbow.

>  They were so excited to find it! They looked around and saw a big tree. The tree was so tall that it had a hole in it. 
> The children ran to the tree and looked around. They saw a big, red ball. The children were so happy to see the ball. They ran to the ball and started to play with it. 
> But then, the ball started to roll away. The children were sad and

Review: 2 / 1 / 0. Readable children/tree/ball episode drops rainbow search.

## bf16-42 · prompt 4

A little bird wanted to cross the river, but its wing was hurt.

>  It wanted to find a way to get to the other side of the river. So, it flew down and looked around. It saw a big tree with a hole in it. The bird was so excited that it couldn't wait to see what was inside.
> The bird flew down and saw a big, shiny rock. It was so pretty! The bird was so happy and thank

Review: 2 / 1 / 0. Locally readable bird/tree/rock exploration drops crossing goal and injury.

## bf16-42 · prompt 5

A rabbit promised to return a borrowed umbrella before sunset.

>  He was so excited to go outside and play. He ran around the garden, looking for something to help him. He saw a big tree with a hole in it. He thought it would be a good place to hide. So he ran to the tree and hid behind it. He hoped he would find a way to hide. 
> The rabbit was so excited that he ran to the tree. He hid behind a tree

Review: 2 / 1 / 0. Readable but looping rabbit hiding episode abandons umbrella promise.

## bf16-42 · prompt 6

Two friends built a small boat, but it sank when they put it in the pond.

>  One day, they decided to go on an adventure. They wanted to go on an adventure, but they were too small to reach the pond.
> Suddenly, they heard a loud noise. It was a big, dark cloud coming from the pond. They were scared and ran away.
> But then, they saw a big fish in the pond. It was a big, dark

Review: 2 / 0 / 0. Already present pond becomes unreachable goal, followed by disconnected noise, flight and fish.

## bf16-42 · prompt 7

Nina found a seed in her pocket and decided to plant it beside the door.

>  She was so excited to see it that she ran to the door and opened it. Inside, she found a big, shiny key. She was so excited and wanted to open it. She took the key and opened it. Inside, she found a small, shiny key. She was so excited and wanted to open it. She took the key and turned it on. She turned the key and the key fle

Review: 2 / 0 / 0. Keys become nested containers and operating objects; seed planting lost.

## bf16-42 · prompt 8

A young bear heard a strange noise outside its cave and went to investigate.

>  He saw a big, dark cave and he was scared. He slowly walked closer to the cave and saw a little bird. The bird was sad and scared. The bear said, "Why are you so scared?"
> The cave replied, "I am lost and I can't find my way home." The bird thought for a moment and said, "I can help you

Review: 2 / 0 / 1. Bear investigates cave/bird but cave becomes lost speaker and bird takes helper role.

## bf16-42 · prompt 9

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  She was very happy and excited to eat them.
> But then, she heard a loud noise. It was a big dog. The dog was barking and running towards her. Lily was scared and ran away.
> But then, she saw a big dog. The dog was barking and running towards her. Lily was scared and ran away. She was scared and ran away.
> But then, she

Review: 2 / 1 / 1. Dog threat and Lily retained, but repeated escape loop leaves cookies/packing unresolved.

## bf16-42 · prompt 10

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  He wanted to make it look nice and fun.
> But his mom said, "No, it's not safe. You need to stay away from the scarf." She said, "But I want to make it look nice."
> Ben was sad. He wanted to make his mom happy. He said, "I want to make it look nice."
> His mom said, "But I don't want to make

Review: 2 / 0 / 0. Mother and Ben repeat contradictory decorating dialogue; borrowed scarf return lost.

## bf16-42 · prompt 11

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  They were very excited and couldn't wait to see what was inside.
> The next day, they decided to go to the park. They saw a big tree with a hole in it. They wanted to see what was inside. They opened the hole and saw a big, shiny rope. They were so excited!
> The rope said, "Let's go see what's inside!" They went inside and saw a big, shin

Review: 2 / 0 / 0. Rescue changes to park/hole/container exploration with speaking rope; stranded turtle forgotten.

## bf16-42 · prompt 12

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  She was very excited and wanted to show it to her mom.
> "Mom, look what I found!" Sara said.
> "That's a flower, Sara. It's a flower. It's a flower, but it's a flower. It's a flower that can bloom and make a fire."
> Sara was excited. She wanted to see the flower. She ran to the flower and pul

Review: 2 / 0 / 0. Flower discovery and dialogue loop without progression; fallen pot ignored.

## bf16-42 · prompt 13

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  The cat was very scared and ran away. The cat was very sad and scared.
> A kind bird saw the cat and asked, "Why are you sad?" The cat said, "I lost my toy. I can't find it." The bird wanted to help the cat, so it flew away and looked for the toy. The cat was very happy and thanked the bird

Review: 2 / 1 / 1. Readable lost-object search with bird, but bell becomes toy and mouse clue is lost.

## bf16-42 · prompt 14

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  Tim was very sad and he wanted to go to the stream. He asked his mom, "Can I go to the stream?"
> His mom said, "Yes, but be careful. It's very dangerous and it's not safe."
> Tim was so excited. He ran to the stream and started to swim. He swam around and around, but he couldn't see the stream. He was so sad

Review: 2 / 0 / 0. Broken bridge becomes swimming permission and inability to see stream while swimming.

## bf16-42 · prompt 15

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  He wanted to play with it, but he was too small. He tried to grab it, but he was too small. He tried to pull it, but it was too heavy. He felt sad and angry. He wanted to play with the toy, but he didn't know how.
> Then, his mom came into the room. She saw the mess and asked what was wrong.

Review: 2 / 1 / 0. Readable difficulty playing with toy and mother response; milk delivery abandoned.

## bf16-42 · prompt 16

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  The little owl was so excited that it started to fly around the dark. The little owl was so excited that it started to fly around the dark. 
> The little owl was so excited that it flew around the darkness. It was so much fun! The little owl was so happy that it flew around the darkness. 
> The little owl was so happy that

Review: 2 / 1 / 1. Owl flies in dark, retaining situation, but repetitive happiness replaces developed resolution.

## bf16-43 · prompt 1

Once upon a time, a small fox found a blue box.

>  The box was very pretty. The fox wanted to see what was inside the box. So, the fox tried to open the box, but it was too hard.
> The fox tried and tried, but the box would not open. The fox was sad. Then, a little bird came and saw the fox. The bird wanted to help the fox. The bird flew up

Review: 2 / 2 / 2. Fox tries to open found box, fails, and bird arrives to help; consistent progression.

## bf16-43 · prompt 2

Mia lost her red ball in the garden. Her friend offered to help.

>  Mia was very happy and excited. She wanted to show her mom and dad how to make the ball.
> Mia and her mom went to the garden. They saw a big, red ball. Mia wanted to play with the ball, but her mom said no. Mia was sad and angry. She wanted to play with the ball.
> Mia and her mom went to the garden. They saw a big, red ball

Review: 2 / 0 / 1. Ball is found, but making it replaces search and garden discovery repeats without progression.

## bf16-43 · prompt 3

The rain stopped, and two children went outside to look for a rainbow.

>  They were so excited to find a rainbow. The rainbow was so bright that they couldn't believe their eyes. 
> The children were so excited. They ran to the rainbow and started to play. They ran around and around until they were all tired. 
> The rainbow was so bright that they couldn't stop smiling. They had so much fun playing in the rainbow. 
> The rainbow was so bright and

Review: 2 / 2 / 2. Children find rainbow and play until tired; consistent fantasy scene, though repetitive.

## bf16-43 · prompt 4

A little bird wanted to cross the river, but its wing was hurt.

>  It was so sad and started to cry. Amy had an idea. She wanted to make a plan to make the river feel better.
> She asked her friend, the bird, to help her. The bird said, "I can help you make the river feel better." The bird was happy and said, "Thank you, Amy. You are a good friend."
> The bird flew away and came

Review: 2 / 0 / 0. Injured bird becomes helper for Amy with unstable crossing roles.

## bf16-43 · prompt 5

A rabbit promised to return a borrowed umbrella before sunset.

>  He was so excited to find it that he ran around the garden, looking for something to return. 
> He saw a big, red ball in the garden. He was so excited and he ran to it. He ran to the ball and grabbed it with his paws. He was so excited and he ran to show his mom.
> When he got to the garden, he saw a beautiful flower. He was so excited and

Review: 2 / 1 / 0. Readable garden/ball sequence but umbrella-return promise disappears; repeated excitement.

## bf16-43 · prompt 6

Two friends built a small boat, but it sank when they put it in the pond.

>  The boat was very happy and excited. It was a special day and it made a loud noise. Tim and his friends were very excited.
> Tim and his friends went to the park. They saw a big tree with a lot of leaves. They wanted to climb the tree and see what was on the other side. They were very excited and started to climb the tree.
> When they got to the top, they saw a big

Review: 2 / 1 / 0. Readable tree-climbing outing abandons sunken-boat problem.

## bf16-43 · prompt 7

Nina found a seed in her pocket and decided to plant it beside the door.

>  She was so excited to see what it was. She put the seed in the pocket and started to plant it. She planted it in the garden and watered it every day. She was so happy to see it grow.
> One day, she saw a little girl playing with her toy car. She was so excited to play with it. She ran to the girl and said, "Hi, I'm Lily

Review: 2 / 0 / 1. Seed is planted and grows, but identity changes from Nina to Lily and toy-car episode replaces it.

## bf16-43 · prompt 8

A young bear heard a strange noise outside its cave and went to investigate.

>  He saw a big, scary bear. The bear was very scared and he wanted to run away. He ran away and hid behind a tree.
> The bear was very scared and he ran away. He didn't want to hurt the bear. He wanted to go back to the cave and find his way back home.
> The bear was very sad and he started to cry. He want

Review: 2 / 1 / 1. Bear investigates and flees a scary bear; repetitive and ambiguous bear references weaken progression.

## bf16-43 · prompt 9

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  She was very happy and excited.
> "Can I have some cookies, please?" she asked.
> "Yes, you can have some cookies, but you have to be careful. It is very hot and can hurt you," Lily said.
> "Thank you, Lily. You are very nice," Ben said.
> They went to the table and sat down. They ate their cookies and drank their cookies. They were happy and

Review: 2 / 0 / 0. Lily asks and answers herself, Ben enters ambiguously, and cookies are drunk; dog/packing lost.

## bf16-43 · prompt 10

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  He put it in his bedroom and went to bed. He was very excited to see the scarf.
> Ben brought the red scarf to his mom. She smiled and said, "This scarf is so nice. I will borrow it for dinner." Ben brought the red scarf to his mom. She put it in the oven and waited for it to bed.
> When

Review: 1 / 0 / 0. Scarf goes in oven and malformed bed clause ends incoherent dinner episode.

## bf16-43 · prompt 11

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  The turtle was very excited and wanted to help. 
> The turtle said, "I will help you, little turtle!" The turtle was very happy and said, "Thank you, turtle!"
> The turtle and turtle worked together to help the turtle. They worked together and soon the turtle was very happy. The turtle was so proud of the t

Review: 2 / 0 / 0. Turtle helpers/recipient indistinguishable and generic happiness replaces hole/rope rescue.

## bf16-43 · prompt 12

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  She was very happy and excited.
> "Look, Sara, I have a flower!" she said. "It is so pretty!"
> Sara smiled and nodded. She wanted to show her mom and dad. She ran to the kitchen and saw the flower. She was excited to see it.
> "Look, Sara, I have a flower!" she said. "It is so pre

Review: 2 / 0 / 0. Sara addresses herself, re-finds flower and repeats dialogue; fallen pot ignored.

## bf16-43 · prompt 13

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  The cat was very scared and wanted to find out what the mouse was doing.
> The cat looked around and saw a big, scary dog. The dog was very friendly and wanted to play with the mouse. The cat said, "Hello, cat! I am a magic dog. I can help you find your way home."
> The cat was very happy and said, "Thank you, cat! I will help you

Review: 2 / 0 / 0. Cat and magic dog speaker identities become confused; bell search abandoned.

## bf16-43 · prompt 14

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  The children were very sad and scared. They did not know what to do.
> Tim's mom saw them and said, "Don't worry, we can fix it." She took the board and put it on the ground. The children were happy and not scared anymore.
> The children worked together to fix the bridge. They used the board to fix the bridge. They worked together and made a beautiful

Review: 2 / 2 / 2. Children react to break, mother reassures, and they use board to repair bridge.

## bf16-43 · prompt 15

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  He was very excited and wanted to show it to his mom.
> "Mom, look at this cup!" Tom said. "It is very expensive. I want to show it to my friend, Sam."
> Mom smiled and said, "That's a very nice cup, Tom. It's very expensive. You can have it if you want."
> Tom was excited and wanted to show Sam his cup. He ran to the

Review: 2 / 1 / 0. Readable cup-showing dialogue drops milk delivery to grandmother and toy obstacle.

## bf16-43 · prompt 16

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  She said, "You can't fly, I will help you."
> The little girl was so excited. She wanted to fly in the sky and see the birds. She asked her mom if she could go. Her mom said yes, but she said, "Yes, you can go."
> The little girl was so excited. She ran to the kitchen and saw the little girl. She was so

Review: 2 / 0 / 0. Owl becomes girl with inconsistent participants and flying episode.

## fp32-42 · prompt 1

Once upon a time, a small fox found a blue box.

>  The fox was very happy and wanted to show it to his friends. He thought it would be fun to play with the box.
> One day, the fox went to the park to play. He saw a big tree and wanted to climb it. He climbed up and up until he reached the top. The fox was so happy to see the fox.
> But then, something unexpected happened. The f

Review: 2 / 0 / 0. Box abandoned for climbing, with fox seeing itself at the top.

## fp32-42 · prompt 2

Mia lost her red ball in the garden. Her friend offered to help.

>  She was so excited to see the ball and she ran to the garden. She saw a big red ball and wanted to play with it. She ran to the ball and started to play with it.
> But then, the ball rolled into the garden. It rolled and rolled until it got stuck in the dirt. The ball was sad and scared. Mia wanted to help the ball, so she dec

Review: 2 / 1 / 1. Ball recovered but subsequent rolling and talking-ball problem have weak transitions.

## fp32-42 · prompt 3

The rain stopped, and two children went outside to look for a rainbow.

>  They were so excited to find it! They looked around and saw a big tree. The tree was so tall that it had a hole in it. 
> The children ran to the tree and looked around. They saw a big, red ball. The children were so happy to see the ball. They ran to the ball and started to play with it. 
> But then, the ball started to roll away. The children were sad and

Review: 2 / 1 / 0. Readable children/tree/ball episode drops rainbow search.

## fp32-42 · prompt 4

A little bird wanted to cross the river, but its wing was hurt.

>  It wanted to find a way to get out of the river, so it decided to go for a walk.
> The bird saw a big tree and thought it would be a good place to climb. So, it started to climb the tree. It was so much fun! The bird was so happy that it started to climb the tree.
> But then, the bird saw a big, shiny rock.

Review: 2 / 0 / 0. Crossing changes to being in river then walking/climbing; repeated climbing without coherent transition.

## fp32-42 · prompt 5

A rabbit promised to return a borrowed umbrella before sunset.

>  He was so excited to go outside and play. He ran around the garden, looking for something to help him. He saw a big tree with a hole in it. He thought it would be a good place to hide. So he ran to the tree and hid behind it. He hoped he would find a way to hide. 
> The rabbit was so excited that he ran to the tree. He hid behind a tree

Review: 2 / 1 / 0. Readable but looping rabbit hiding episode abandons umbrella promise.

## fp32-42 · prompt 6

Two friends built a small boat, but it sank when they put it in the pond.

>  One day, they decided to go on an adventure. They wanted to go on an adventure, but they were too small to reach the pond.
> Suddenly, they heard a loud noise. It was a big, dark cloud coming from the pond. They were scared and ran away.
> But then, they saw a big fish in the pond. It was a big, dark

Review: 2 / 0 / 0. Already present pond becomes unreachable goal, followed by disconnected noise, flight and fish.

## fp32-42 · prompt 7

Nina found a seed in her pocket and decided to plant it beside the door.

>  She was so excited to see it that she ran to the door and opened it. Inside, she found a big, shiny key. She was so excited and wanted to open it. She took the key and went outside to look for the key.
> When she opened the door, she saw a small door in the corner. She opened it and saw a room full of toys and treats. She was so excited to

Review: 2 / 0 / 0. Nested key and door discoveries replace seed planting without stable objects.

## fp32-42 · prompt 8

A young bear heard a strange noise outside its cave and went to investigate.

>  He saw a big, dark cave and he was scared. He slowly walked closer to the cave and saw a little girl. She was so scared that she ran away. The bear was very scared and ran away. He was so scared that he started to cry.
> The girl saw the bear and said, "Don't be scared, I'm here to help you

Review: 2 / 1 / 1. Bear and girl react to fear, flee and offer help, but cause and progression are weak.

## fp32-42 · prompt 9

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  She was very happy and excited to eat them.
> But then, she heard a loud noise. It was a big dog. The dog was barking and running towards her. Lily was scared and ran away.
> But then, she saw a big dog. The dog was barking and running towards her. Lily was scared and ran away. She was scared and ran away.
> But then, she

Review: 2 / 1 / 1. Dog threat and Lily retained, but repeated escape loop leaves cookies/packing unresolved.

## fp32-42 · prompt 10

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  He wanted to make it look nice and fun.
> But his mom said, "No, it's not safe. You need to stay away from the scarf." She said, "But I want to make it look nice."
> Ben was sad. He wanted to make his mom happy. He said, "I want to make it look nice."
> His mom said, "But I don't want to make

Review: 2 / 0 / 0. Mother and Ben repeat contradictory decorating dialogue; borrowed scarf return lost.

## fp32-42 · prompt 11

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  They were very excited and couldn't wait to see what was inside.
> The next day, they decided to go to the park. They saw a big tree with a hole in it. They were so excited! They ran to the hole and looked inside. They saw a big, shiny rock. They were so excited!
> The rocks were so pretty and the sun was shining. They were so happy and excited

Review: 2 / 1 / 0. Locally readable park exploration abandons stranded turtle and rescue.

## fp32-42 · prompt 12

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  She was very excited and wanted to show it to her mom.
> "Mom, look what I found!" Sara said.
> "That's a flower, Sara. It's a flower. It's a flower, but it's a flower. It's a flower that can bloom and make a fire."
> Sara was excited. She wanted to see the flower. She ran to the flower and tried

Review: 2 / 0 / 0. Flower discovery and dialogue loop without progression; fallen pot ignored.

## fp32-42 · prompt 13

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  The cat was very scared and ran away. The cat was very sad and scared.
> A kind bird saw the cat and asked, "Why are you sad?" The cat said, "I lost my toy. I can't find it." The bird wanted to help the cat, so it flew away and looked for the toy. The cat was very happy and thanked the bird

Review: 2 / 1 / 1. Readable lost-object search with bird, but bell becomes toy and mouse clue is lost.

## fp32-42 · prompt 14

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  Tim was very sad and he wanted to go to the stream. He asked his mom, "Can I go to the stream?"
> His mom said, "Yes, but be careful. It's very dangerous and it's not safe."
> Tim was so excited. He ran to the stream and started to swim. He swam around and around, but he couldn't see the stream. He was so sad

Review: 2 / 0 / 0. Broken bridge becomes swimming permission and inability to see stream while swimming.

## fp32-42 · prompt 15

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  He wanted to play with it, but he was too small. He tried to grab it, but he was too small. He tried to pull it, but it was too heavy. He felt sad and angry. He wanted to play with the toy, but he didn't know how.
> Then, his mom came into the room. She saw the mess and asked what was wrong.

Review: 2 / 1 / 0. Readable difficulty playing with toy and mother response; milk delivery abandoned.

## fp32-42 · prompt 16

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  The little owl was so excited that it started to fly around the dark. The little owl was so excited that it started to fly around the dark. 
> The little owl was so excited that it flew around the darkness. It was so much fun! The little owl was so happy that it flew around the darkness. 
> The little owl was so happy that

Review: 2 / 1 / 1. Owl flies in dark, retaining situation, but repetitive happiness replaces developed resolution.

## fp32-43 · prompt 1

Once upon a time, a small fox found a blue box.

>  The box was very old and had a big, red box. The fox wanted to see what was inside the box.
> The fox tried to open the box, but it was too hard. The box fell down and broke. The fox was sad and scared. The fox had an idea. He asked his friend, the bird, to help him. The bird was happy to see the fox.
> The b

Review: 2 / 1 / 1. Opening the box remains the goal, but nested box description and break sequence are awkward.

## fp32-43 · prompt 2

Mia lost her red ball in the garden. Her friend offered to help.

>  Mia was very happy and excited. She wanted to show her mom and dad how to make the ball.
> Mia and her mom went to the garden. They saw a big, red ball. Mia wanted to play with the ball, but her mom said no. Mia was sad and angry. She wanted to play with the ball.
> Mia and her mom went to the garden. They saw a big, red ball

Review: 2 / 0 / 1. Ball is found, but making it replaces search and garden discovery repeats without progression.

## fp32-43 · prompt 3

The rain stopped, and two children went outside to look for a rainbow.

>  They were so excited to find a rainbow. The rainbow was so bright that they couldn't believe their eyes. 
> The children were so happy to find the rainbow. They ran around the park, looking for the rainbow. Suddenly, they heard a loud noise. It was a big rainbow! 
> The children were so excited. They ran to the rainbow and saw the rainbow. They ran

Review: 2 / 0 / 1. Rainbow retained but already-found rainbow becomes search/discovery again and event progression loops.

## fp32-43 · prompt 4

A little bird wanted to cross the river, but its wing was hurt.

>  It was so sad and started to cry. Amy had an idea. She wanted to make a plan to make the river feel better.
> She asked her friend, the bird, to help her. The bird said, "I can help you make the river feel better." The bird was happy and said, "Thank you, Amy. You are a good friend."
> The bird flew away and came

Review: 2 / 0 / 0. Injured bird becomes helper for Amy with unstable crossing roles.

## fp32-43 · prompt 5

A rabbit promised to return a borrowed umbrella before sunset.

>  He was so excited to find it that he ran around the garden, looking for something to return. 
> He saw a big, red ball in the garden. He was so excited and he ran to it. He ran to the ball and grabbed it with his paws. He was so excited and he ran to show his mom.
> When he got to the garden, he saw a beautiful flower. He was so excited and

Review: 2 / 1 / 0. Readable garden/ball sequence but umbrella-return promise disappears; repeated excitement.

## fp32-43 · prompt 6

Two friends built a small boat, but it sank when they put it in the pond.

>  The boat was very happy and excited. It was a very special day.
> One day, Tim and his friends went to the park. They saw a big tree with a lot of leaves. Tim wanted to climb the tree and see what was on the other side.
> Tim's friends were excited to see the tree. They all wanted to climb the tree. They started to climb the tree. Tim was very careful not

Review: 2 / 1 / 0. Readable tree-climbing outing abandons sunken-boat problem.

## fp32-43 · prompt 7

Nina found a seed in her pocket and decided to plant it beside the door.

>  She was so excited to see what it was. She put the seed in the pocket and started to plant it. She planted it in the garden and watered it every day. She was so happy to see it grow.
> One day, she saw a little girl playing with her toy car. She was so excited and wanted to play with it. She ran to the girl and said, "Hi, I

Review: 2 / 1 / 2. Seed is planted, watered and grows, but continuation shifts abruptly to a girl and toy car.

## fp32-43 · prompt 8

A young bear heard a strange noise outside its cave and went to investigate.

>  He saw a big, scary bear. The bear was very scared and he wanted to run away. He ran away and hid behind a tree.
> The bear was very scared and he ran away. He didn't want to hurt the bear. He wanted to go back to the cave and find his way back home.
> The bear was very scared and he ran away. He never found

Review: 2 / 1 / 1. Bear investigates and flees a scary bear; repetitive and ambiguous bear references weaken progression.

## fp32-43 · prompt 9

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  She was very happy and excited.
> "Can I have some cookies, please?" Lily asked.
> "Yes, you can have some cookies, but be careful. The cookies are not for us. They are for us to eat," Ben said.
> "Thank you, Ben. You are very nice," Lily said.
> They ate the cookies and drank some water. They were happy and full.
> "Thank you, L

Review: 2 / 0 / 0. Cookies are both not for us and for us; ownership roles confused and dog problem dropped.

## fp32-43 · prompt 10

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  He put it in his bedroom and went to bed. He was very happy.
> But then, something bad happened. The scarf started to move! It was not a scarf, it was a big, shiny star. Ben was scared and ran away.
> Ben ran after the starfish. He saw a big, shiny star. He wanted to take it

Review: 2 / 0 / 0. Scarf becomes star then starfish with unstable object identity; return promise lost.

## fp32-43 · prompt 11

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  The turtle was very excited and said, "I will help you, little turtle!"
> The turtle tried to help, but it was too small. The turtle was sad and said, "I can't help you, I will help you." The turtle tried to help, but it was too small. The turtle was too small and could not fly.
> The turtle had an idea. It

Review: 2 / 0 / 0. Turtle addresses itself, contradicts ability to help, and shifts to flying; hole/rope lost.

## fp32-43 · prompt 12

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  She was very happy and excited.
> "Look, Sara, I found a flower!" she said. She ran to the flower and put it in her pocket. She wanted to show it to her mom.
> "Look, mom, I found a flower!" Sara said. She put the flower in her pocket and went to show her mom.
> "Look, mom, I found a flower!" S

Review: 2 / 0 / 0. Sara addresses herself, re-finds flower and repeats dialogue; fallen pot ignored.

## fp32-43 · prompt 13

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  The cat was very scared and wanted to find out what the mouse was doing.
> The cat looked around and saw a big, scary dog. The dog was very friendly and wanted to play with the mouse. The cat said, "Hello, cat! I am not scared of you. I am a magic dog. I can help you find your way home."
> The cat was very surprised and said, "

Review: 2 / 0 / 0. Cat becomes speaker identifying as magic dog; bell and mouse clue lost.

## fp32-43 · prompt 14

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  The children were very sad and scared. They did not know what to do.
> Tim's mom saw them and said, "Don't worry, we can fix it." She took the board and put it on the ground. The children were happy and not scared anymore.
> The children worked together to fix the bridge. They used the board to fix the bridge. They worked together and fixed the br

Review: 2 / 2 / 2. Children react to break, mother reassures, and they use board to repair bridge.

## fp32-43 · prompt 15

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  He was very excited and wanted to show it to his mom.
> "Mom, look at this cup!" Tom said. "It is very expensive. I want to show it to my friend, Sam."
> Mom smiled and said, "That's a very nice cup, Tom. It's very expensive. You can have it if you want to share it with Sam."
> Tom was excited and said, "Yes, Mom.

Review: 2 / 1 / 0. Readable cup-sharing dialogue drops milk delivery to grandmother and toy obstacle.

## fp32-43 · prompt 16

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  She said, "You can't fly, I'm going to fly away!"
> The little girl was so excited. She wanted to fly, but she was too scared to fly. She tried to fly away, but she couldn't. She flew away, but she couldn't fly.
> The little girl was so sad. She wanted to fly away, but she couldn't f

Review: 2 / 0 / 0. Owl becomes girl and flying ability contradicts itself.
