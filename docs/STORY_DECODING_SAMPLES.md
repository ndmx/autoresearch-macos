# All frozen decoding samples

Run `story-decoding-20260925T174340Z-49e707`. All64 outputs; no selection. [Protocol and results](STORY_DECODING.md).

Ratings: grammar / coherence / premise, each0–2. All outputs reached96-token cap; incomplete ending alone was not penalized.

## Model 42 · greedy · sampling seed None · prompt 1

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  She was very happy and excited to see the cookies.
> But then, she saw a big, scary monster. It was a loud noise and it made her feel scared. She tried to run away, but she was too scared. She tried to run away, but she could not. She tried to run away, but she could not.
> But then, a big dog came running towards her. The dog

Review: 2 / 1 / 0. Locally understandable fear/escape episode with strong repetition; cookies/dog problem dropped.

## Model 42 · greedy · sampling seed None · prompt 2

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  He was very excited and wanted to show his mom the scarf.
> But his mom said, "No, it's too late. You can't have it. It's too late. You can't have it."
> Ben was sad and started to cry. He wanted to make his mom happy. He said, "Mom, I want to make it better!"
> His mom said, "Okay, but be care

Review: 2 / 1 / 1. Scarf and home/family remain, but arbitrary refusal and repeated dialogue leave return promise unresolved.

## Model 42 · greedy · sampling seed None · prompt 3

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  They were very excited to see what was inside.
> "Let's go to the store and get some food," said the turtle. The turtle was very excited and said, "Yes, let's go!"
> They went to the store and found a big, red apple. They were so excited! They couldn't wait to see what was inside.
> When they got to the store, they saw a big, red apple. The turtle

Review: 2 / 0 / 0. Turtle is inexplicably free and shopping; repeated apple discovery replaces hole rescue.

## Model 42 · greedy · sampling seed None · prompt 4

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  It was so pretty and it made her feel happy.
> Sara took the pot and put it in her pot. She put it on and went outside. She saw a big, red flower. She thought it was funny.
> Sara took the flower and put it on her head. She put it on her head and went outside. She saw the flower and the flower. She smiled and said, "Thank you

Review: 2 / 0 / 0. Pot goes inside itself and is worn; flower-on-head loop ignores fallen pot.

## Model 42 · greedy · sampling seed None · prompt 5

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  The cat was scared and didn't know what to do. The cat was scared and ran away.
> The cat was very sad and didn't know what to do. Then, a kind bird saw the cat and asked, "Why are you scared, cat?"
> The cat said, "I am scared of the ring. I am scared of the ring. I am scared of the ring.

Review: 2 / 1 / 1. Consistent cat fear and bird response to ringing, but repetitive and does not address finding bell.

## Model 42 · greedy · sampling seed None · prompt 6

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  Tom was very sad and he was very sad.
> He asked his mom, "Why are you sad?"
> His mom said, "I'm sorry, Tom. I'm sorry I didn't mean to make you feel better."
> Tom smiled and said, "It's okay, Mom. We can fix it together."
> They worked together to fix the bridge. They worked hard

Review: 2 / 1 / 2. Returns to fixing the broken bridge together; earlier apology and sadness roles are confused.

## Model 42 · greedy · sampling seed None · prompt 7

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  He was very excited and wanted to show it to his grandmother. He ran to the kitchen and started to put the cup in his pocket. He was so excited to see what was inside.
> When he got there, he saw a big, shiny toy car. He was so happy! He ran to the toy car and showed it to his grandmother. She said, "Look

Review: 2 / 0 / 1. Keeps Tom, cup, grandmother and toy, but puts milk cup in pocket and confuses what is being inspected.

## Model 42 · greedy · sampling seed None · prompt 8

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  The owl was very excited and said, "Yes, I want to go to the park!"
> The little owl was so excited. She wanted to go on the swing, but she was too scared to go. She asked her mom for help. Her mom said, "Let's go to the park and see the swing."
> The little owl was excited and said, "Yes, let's go!" They went to the sw

Review: 2 / 1 / 0. Understandable owl/mother swing outing but replaces fear of flying in dark.

## Model 42 · nucleus · sampling seed 101 · prompt 1

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  She wanted to drink a juice and then touch it, too.
> Lily said, "Maybe the juice is going to be a drum!" Ben didn't know. "We are excited for the drum in the juice!" he said. Lily smiled and jumped on the table with the juice.
> Mom was making a drum. She said, "Don't worry, L

Review: 2 / 0 / 0. Juice/drum transformation and Ben/Mom replace cookies/dog situation without explanation.

## Model 42 · nucleus · sampling seed 101 · prompt 2

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  Ben was very excited because he wanted to wear it, but his heart was really fast. He tried to resist the rabbit, but it couldn't.
> He was so excited that he ran to the car. He wanted to go, but the car wouldn't move. Ben saw the car go fast. He jumped and ran to the car. He got in for his eyes. Then he shouted,

Review: 1 / 0 / 0. Unintroduced rabbit, moving/nonmoving car contradiction and awkward eye phrase drop scarf return.

## Model 42 · nucleus · sampling seed 101 · prompt 3

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  The rope was very happy and said to the rope, "Please don't sway me, rope!"
> The rope heard a loud noise. "Oh no, bear! I am sorry I could sway away!" said the rope, and it began to sing. The rope was sad and made a big mess.
> The rope tried to stop the rope, but it couldn't

Review: 2 / 0 / 0. Rope becomes multiple unstable actors singing and stopping itself; turtle rescue disappears.

## Model 42 · nucleus · sampling seed 101 · prompt 4

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  It had a big purple hat and a mark.
> "Mine!" Sara said.
> "Mine!" the pot said.
> Mine smiled and said, "No, it's mine!"
> "Sw, my mine is too hot!"
> Mine was sad, but she did not want to share. She tried to get it, but it was too hot. The mine spilled all over the floor. The flowers were all around and

Review: 1 / 0 / 0. Mine becomes character/substance; unrelated hat and heat narrative.

## Model 42 · nucleus · sampling seed 101 · prompt 5

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  The cat was shouting at the cat, "Help me! I think I am safe!" The cat shouted and ran away.
> The cat followed the cat and saw a little bird. The bird was hiding under a tree branch. The cat was scared, but the cat had a plan. The cat thought that it could do something special. The cat saw a bird on the ground.
> The bird looked

Review: 2 / 0 / 0. Cat shouts at and follows itself; bell search replaced by unrelated bird plan.

## Model 42 · nucleus · sampling seed 101 · prompt 6

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  Tom was very angry and she said: "No one was broken!"
> An old and called Tom's friends to help him. Together, Tom and Sue worked together to make the stream breeze. They used sticks and frogs, frogs and frogs and sheep ran around the stream, shining in the stream.
> As they were finally finished, Tom's bridge started to mel

Review: 0 / 0 / 1. Bridge/stream and repair effort remain but malformed clauses and animal list make events incoherent.

## Model 42 · nucleus · sampling seed 101 · prompt 7

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  Tom wanted to show his grandmother her shoes.
> "Grandmother, I have some hot milk, please," Tom said.
> "No, Tom. That is mine. You can't have it," Grandmother said.
> But Tom didn't listen. He took the mother to the doctor, the doctor. He made him very mad. The doctor said, "I have a sick

Review: 2 / 0 / 0. Milk request reverses delivery, followed by unexplained doctor and mother episode.

## Model 42 · nucleus · sampling seed 101 · prompt 8

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  The little owl was a bit sad and scared. She said to the little owl, "You're so bad! I want to go to the park and wear it!"
> The little owl ran up to the window and pulled out a special cloth. She said to the little owl, "Have a big pulling over your eyes and you need it to hurt you." The lit

Review: 1 / 0 / 0. Self-address, cloth and harm dialogue have no stable relation to flying fear.

## Model 42 · nucleus · sampling seed 202 · prompt 1

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  She liked to taste the cookies. She also had a big, dirty crown on her plate.
> One day, Ben saw a girl with a sparkly waffle on it. She asked, "Can I play with the spark?" The girl said, "Yes, but be careful. They are very special."
> Ben felt guilty. He wanted to play too. He grab

Review: 1 / 0 / 0. Cookies replaced by unrelated Ben, crown, waffle and spark events.

## Model 42 · nucleus · sampling seed 202 · prompt 2

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  As he was cleaning, he found something shiny at the bottom of the table.
> When he came home, he told his mommy, "Look, I found a button on the table!" His mommy smiled and said, "That's a dull, graceful cat. But now you have to say hello."
> Just then, a sad cat came up to him and said, "

Review: 2 / 0 / 0. Button becomes cat; scarf promise disappears.

## Model 42 · nucleus · sampling seed 202 · prompt 3

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  They needed to measure the hole into more hole. They looked around and found a tree.
> "Let's push this high under this tree," said the mouse. "I can get it, and then we can see the mouse." The mouse was scared but wanted to help, so it tried to push the rope into small hole.
> "Don't worry, little mouse. I'll help you push the hole." said the

Review: 1 / 0 / 1. Rescue-related hole and rope retained; nonsensical measuring/pushing holes and mouse roles.

## Model 42 · nucleus · sampling seed 202 · prompt 4

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  It was baking and gloomy.
> "Look, Sara, the pot! The pot is gloomy!" she said.
> Sara was surprised. She had never seen pot that vegetloom before. "It is an potato. It's gloomy and I like it," she said.
> The potato was gloomy and happy. Sara and the potato were overoming.

Review: 0 / 0 / 0. Invented forms and pot/potato changes derail the flower incident.

## Model 42 · nucleus · sampling seed 202 · prompt 5

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  He looked inside, and saw a little girl named Mia. Mia was very curious and wanted to be friends with Mia.
> Mia asked Mia if she wanted to be friends. Mia said yes, but she did not know that Mia had to be jealous. She pushed Mia with her hands, but she made a mess.
> Mia started to draw a big circle on the ground.

Review: 2 / 0 / 0. Cat/mouse story becomes multiple self-referential Mia actors.

## Model 42 · nucleus · sampling seed 202 · prompt 6

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  "We can use it, two and three," said Mum.
> They finished their snacks and walked back to their homes. They put the pieces back together, but the rooms were away. The children started to quarrel and no longer left.
> Suddenly, their mom was right. She was very angry and scared. "We can fix it without something. But we have to get home," she said.
> "What do we

Review: 1 / 0 / 0. Rooms, snacks and mother appear in disconnected repair discussion.

## Model 42 · nucleus · sampling seed 202 · prompt 7

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  Tom asked, "Can I have this cup, please?" He said, "Yes, please!"
> His grandmother looked at him and said, "No, Tom. Don't touch the toy too, Tom. It's not safe." But Tom was curious and wanted to know what to do.
> His grandmother said, "Let's go to the park now. There is a big sack at

Review: 2 / 0 / 0. Tom asks and answers himself about cup already held; grandmother then switches to park/sack.

## Model 42 · nucleus · sampling seed 202 · prompt 8

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  The owl liked to move, but the owl wanted to keep it safe. One day, it got so dark and the owl stopped. Suddenly, the owl heard a voice. It was a little fairy!
> The fairy was very kind and surprised. It asked the little owl what it was and if the owl could go. The owl was very surprised.

Review: 2 / 1 / 1. Owl and darkness remain in a readable fairy encounter, but fear/support goal does not progress.

## Model 42 · nucleus · sampling seed 303 · prompt 1

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  He was not nervous, but he had to make a mess.
> "No, it's mine!" said Ben, with a big heart.
> "But Mine!" he said. "It's mine!" But Mom was worried.
> He grabbed a ball and tried to get it down. The ball stopped and the ball fell down. Ben shouted. "Help! Come on

Review: 1 / 0 / 0. Dog/Lily replaced by Ben/Mom and a ball with no clear transition.

## Model 42 · nucleus · sampling seed 303 · prompt 2

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  
> One day, he took his scarf and went to the store. When he arrived at the store, he found that the scarf had bought out a fork. He was very happy.
> His mother said, "It's so cute for you to give it to your family. It is a special car, too. It will be lots of fun. 
> Soon, the bunch of car visits the store

Review: 1 / 0 / 0. Scarf buys fork and becomes car; promised return disappears.

## Model 42 · nucleus · sampling seed 303 · prompt 3

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  There was a cushion in the deep hole. The frightened turtle said, "I need to escape this rope!"
> A nice squirrel heard the frightened turtle. "I will rescue the rope!" The squirrel said, "No, it is mine. You can use the rope to help you save the animals." But the squirrel was too big and it was too small

Review: 2 / 0 / 1. Keeps hole and rope, but rescue target switches between turtle and rope; conflicting size references.

## Model 42 · nucleus · sampling seed 303 · prompt 4

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  It was very pretty and pretty. She was so excited and decided to cover the flower with some colors. The flower was so pretty and the flower was sad.
> The flower looked very nice and tired. Sara took a deep bite of the flower. She said, "I have so much fun! Can I sleep now?"
> The flower replied, "Yes, I forg

Review: 2 / 0 / 0. Covering/eating/talking flower episode ignores fallen pot and changes goal without explanation.

## Model 42 · nucleus · sampling seed 303 · prompt 5

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  The cat was so scared that the cat hid inside the house. A big, frightened mouse saw the cat near the bed. The mouse said, "Help me, please!"
> The cat looked at the mouse and saw that the cat was frightened. She said, "I am scared. Can I help you?" The mouse said, "Yes, please!" She carefully picked up a piece of

Review: 2 / 0 / 1. Cat/mouse near bed remain, but frightened actor and helper references are confused.

## Model 42 · nucleus · sampling seed 303 · prompt 6

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  It was a soft and furn.
> "What can we do?" Suddenly, the board sppped away and shouted out at it. "A parent! Can we get it back?"
> The children looked at each other and shouted. They shouted, "Sk you mom!"
> Her mom said, "Yes, the board is broken. You can use it to fix my toys and make them happ

Review: 0 / 0 / 1. Broken board still acknowledged, but invented words and talking board/toy repair derail bridge situation.

## Model 42 · nucleus · sampling seed 303 · prompt 7

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  He thought it would be fun to take the cup from his grandmother. But he did not want to share it with the children. He said, "No, that is mine. You can do it alone." But grandmother did not listen. He said, "No, you should not let it go away. Grandmare might not be fun." 
> The brother started to chase Tom, and the cup f

Review: 1 / 0 / 0. Cup ownership reversed, unexplained children and brother, unstable grandmother reference.

## Model 42 · nucleus · sampling seed 303 · prompt 8

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  They did a big smile and went outside to the shore.
> The owl saw a little boy with a flashlight. The little boy was not sure if the boy was near it. The boy was bad and chased but he did not get into the boy.
> A big bird saw the boy in the sky. The bird was crying, but it also brought it to the

Review: 0 / 0 / 0. Malformed clauses and repeated boy-role confusion replace owl flying problem.

## Model 43 · greedy · sampling seed None · prompt 1

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  Lily was very happy.
> "Can I have some cookies?" Lily asked.
> "Yes, you can have some cookies," Ben said.
> They went to the table and started to eat the cookies. They were very happy.
> But then, something unexpected happened. A big bird flew down and took the cookies from Lily's hand. The cookies fell down and made a loud noise. Lily and B

Review: 2 / 1 / 1. Cookies and Lily remain in a readable eating/bird episode; dog and packing goal dropped, ownership unclear.

## Model 43 · greedy · sampling seed None · prompt 2

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  He put it in his bed and went to bed.
> One day, Ben saw a big red scarf in the kitchen. He wanted to eat it, but he was too small. He tried to reach the scarf, but it was too high. He tried and tried, but he could not reach it.
> Then, a big bird came and took the scarf away. Ben was sad

Review: 2 / 0 / 0. Scarf moves from bed to kitchen and becomes food; return promise abandoned.

## Model 43 · greedy · sampling seed None · prompt 3

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  
> "Hello, turtle," said the turtle. "I am a turtle. I am a turtle. I can help you find your way home."
> The turtle was very happy. "Thank you, turtle," said the turtle. "I will help you find your home."
> The turtle and the turtle walked together. They walked and walked until they found the t

Review: 2 / 0 / 0. Turtle talks to itself and is already walking; hole/rope rescue dropped.

## Model 43 · greedy · sampling seed None · prompt 4

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  She was very happy and excited.
> Sara wanted to see the flower grow. She ran to the flower and saw a big, red flower. She wanted to pick it up. She ran to the flower and picked it up. She took it home and put it in her pocket.
> But the flower was not a flower. It was a big, red flower. It was very pretty

Review: 2 / 0 / 0. Flower is declared not a flower and immediately a flower; fallen pot ignored.

## Model 43 · greedy · sampling seed None · prompt 5

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  She was very surprised and said, "What is that?"
> The cat replied, "I don't know, but I don't know what it is."
> The cat thought for a moment and said, "I know, but I can't find it. I know where it is."
> The cat and the mouse looked around and saw a big, friendly dog. The dog said, "I know where this is!" The cat said,

Review: 2 / 0 / 1. Keeps cat/mouse searching, but contradictory claims of knowing location stall progress.

## Model 43 · greedy · sampling seed None · prompt 6

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  The boys were very sad and scared.
> Tim's mom said, "Let's go to the store and buy a new toy. It's a big, red ball. We can buy it." Tim was very excited and said, "Yes, mom. I want to buy it."
> At the store, Tim saw a big, red ball. He wanted to play with it. He asked his mom, "Can I have

Review: 2 / 1 / 0. Readable shopping episode after fear, but broken bridge is abandoned.

## Model 43 · greedy · sampling seed None · prompt 7

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  He wanted to play with it, but he was too small. He asked his mom for help. She said, "Tom, can you help me?"
> His mom said, "Yes, I can help you. But be careful, it might be dangerous. Don't be careful."
> Tom was scared. He did not want to be careful. He wanted to be careful. He said, "No, I

Review: 2 / 0 / 0. Mother asks and answers her own question; careful/not-careful contradictions; delivery premise lost.

## Model 43 · greedy · sampling seed None · prompt 8

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  She said, "Let's go to the park and see what's inside."
> The little girl was excited. She said, "Okay, I will go to the park."
> The little girl was excited. She said, "Yes, I will go!"
> The little girl was so excited. She ran to the park and saw a big tree. She wanted to climb it. But when she got to the top, she s

Review: 2 / 0 / 0. Owl becomes girl and repeated park dialogue replaces flying premise.

## Model 43 · nucleus · sampling seed 101 · prompt 1

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  Lily liked to play with the cookies and make it go fast.
> One day, Lily wakes up early. She shook the joke on the table. Splash! She grabbed the table with the cookies. But, the cookies were too high for her to play. Lily started to panic.
> "Are you ready?" Lily asked. "We have a number!" Her friend said. "That is too

Review: 1 / 0 / 0. Cookies become things to drive/play; disconnected joke and number dialogue.

## Model 43 · nucleus · sampling seed 101 · prompt 2

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  
> One day, Ben went to the beach with his dad. He said, "Can I try your scarf too? I need a boo-boo to help you."
> His dad looked at the fierce lady and said, "It's ok. We can share the red scarf, if we are good, ok. Just give some time you like."
> So, Ben and his d

Review: 1 / 0 / 0. Scarf ownership shifts to dad; unexplained lady and malformed time request.

## Model 43 · nucleus · sampling seed 101 · prompt 3

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  So, he flew around the ladder and gathered all his friends in the sun. 
> Suddenly, a big wave came and took all the friends away. Ameling, the ladder was very bright and warm. He pulled his back out of the trash and ran around the little girl to get his toys. 
> The big wave looked at him and said,

Review: 1 / 0 / 0. Unexplained ladder, wave, trash and girl replace turtle rescue; invented word.

## Model 43 · nucleus · sampling seed 101 · prompt 4

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  She was scared and did not know what to do. She wanted to touch it.
> One day, Sara saw a new spade. It was a twist. Sara did not want to hurt her. She ran to the spade and opened the door. The spade was peaceful. She was very sad. She did not have a new spade for her.
> Sara's friend, Tom, c

Review: 1 / 0 / 0. Spade becomes door/person with inconsistent emotions; fallen pot problem dropped.

## Model 43 · nucleus · sampling seed 101 · prompt 5

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  She said, "Little bell, do you want to do something for my family?"
> The cat was nervous but she wanted to help her mouse. So, she and her mouse walked around the mouse, looking for something nice to do. They saw a big rock, and there were five bells. They asked the other animals, "Can I help you?" The animals nodded and

Review: 2 / 0 / 0. Mouse is walked around as place; helping family and five-bell scene replace finding lost bell.

## Model 43 · nucleus · sampling seed 101 · prompt 6

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  The boy was very excited and shouted, "Be careful! That will be fun!"
> Tim slowly climbed down the street and waved his hands. He suddenly suddenly darkened. The dark was getting close to the ground and lightly began to move!
> The boy was so scared, he started to panic. He looked inside his hands and saw a

Review: 1 / 0 / 0. Boy darkening and moving darkness replace bridge incident; malformed progression.

## Model 43 · nucleus · sampling seed 101 · prompt 7

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  "Mommy, look! A toy is the floor!" he shouted.
> Mommy smiled and said, "That is a naughty dog. You're making too much toy." Tom looked up and saw that the dog was tired and said, "No, thank you, I'm going to play with you. Let's race tomorrow and get some food."
> They ran as fast as they could

Review: 1 / 0 / 0. Toy becomes dog and actors change; milk delivery lost.

## Model 43 · nucleus · sampling seed 101 · prompt 8

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  She saw an interesting shell on the wall and knew it had a label that said "please".
> The little girl was so curious that she started to explore the shell. She explored, exploring, and in a big green garden with the interesting shells, searching for somewhere else. She found a small, dry tree and stopped on a bench.
> When she looked around, she saw something shin

Review: 1 / 0 / 0. Owl changes into girl; malformed exploration clause and unrelated shell episode.

## Model 43 · nucleus · sampling seed 202 · prompt 1

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  Lily's dog, Spot, came over to her. He lived with Lily, sister, Lily, and Sue.
> "Lily, do you have a bad dog?" Spot asked, giving her a bad dress with a horn on it. He said, "You can't have my toys for me. I have a bad dress. I'll wash it for you."
> Lily felt sor

Review: 1 / 0 / 0. Duplicated household names and dog/dress dialogue drop cookies situation.

## Model 43 · nucleus · sampling seed 202 · prompt 2

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  "Mommy will be soon," he said.
> Mommy smiled. She started to hurt Ben'sselves in their kitchen. Ben looked around and saw his sister's car. He thought it was so cool. "Mommy, I'm very so happy," he said. His sister smiled and hugged him.
> Mommy saw Ben and Ben wipe his mouth

Review: 0 / 0 / 0. Malformed possessive and clauses; unrelated kitchen injury/car narrative.

## Model 43 · nucleus · sampling seed 202 · prompt 3

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  
> The big turtle said, "Shoive in this rope!" 
> The big turtle and little turtle started to play. But then, something unexpected happened. The big turtle stopped and looked at the turtle. "Oh no," said a voice. "Can you help me fix this?" 
> The turtle looked at the turtle and smiled. "Don

Review: 1 / 0 / 1. Turtles and rope remain, but invented command and ungrounded repair dialogue do not advance rescue.

## Model 43 · nucleus · sampling seed 202 · prompt 4

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  She watered it it every day. She felt happy and excited. She wanted to show it to her friends.
> One day, Sara went to her garden. She asked her mom, "Can I pick the flower with your pot?" Her mom said, "Yes, you can pick it. It looks delicious."
> Sara asked her mom, "What does it do?" Her mom said, "The pre

Review: 1 / 1 / 0. Flower/garden conversation is locally readable but ignores fallen pot, with duplicated word and awkward question.

## Model 43 · nucleus · sampling seed 202 · prompt 5

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  It was Mouse and the little bell. The cat was scared, but it seemed to buried. The cat said to the mouse, "Don't worry, I will help you. We will come back to our home and find your friend."
> The mouse looked up and saw a little mouse near the bed. The mouse was very brave and said, "That sounds fun! I'm

Review: 1 / 0 / 0. Malformed buried clause; help shifts to finding mouse friend rather than lost bell.

## Model 43 · nucleus · sampling seed 202 · prompt 6

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  A few steps, it became strong and light and bright. "This is dangerous!" shouted the boy.
> The other kids started to rub the dog and the rub. "It's getting scared of it!" said the boy.
> "Please stay here," said the boy. "Do you want to keep it?" The other kids listened to Tom and started to calm down the bridge. "

Review: 1 / 0 / 1. Bridge danger is retained but dog/rub references and calming bridge make repair incoherent.

## Model 43 · nucleus · sampling seed 202 · prompt 7

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  "What's this, mom?" he asked. His mom replied, "It's a toy. It's a expensive toy car that might spray the water."
> Tom smiled. "Yes, he can do it! But I'll be careful."
> Tom thanked his mom and walked outside. He walked into the chairs. When he got there, he saw a rabbit racing. It was

Review: 1 / 0 / 0. Toy inquiry drifts into outdoor rabbit race; milk delivery abandoned and awkward grammar.

## Model 43 · nucleus · sampling seed 202 · prompt 8

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  She watched as it flew in the air and talked to it to.
> Suddenly, a voice of the animals laughed and replied, "That's my friend! I'll fly away!" The owl quickly removed her life. She said, "Oh, what do you want?"
> A kind little bird heard Sud and asked, "What are you doing, little girl?"
> The

Review: 1 / 0 / 0. Awkward clauses and owl becomes little girl; unexplained removal of life.

## Model 43 · nucleus · sampling seed 303 · prompt 1

Lily baked some cookies for her friend. Before she could pack them, her dog jumped onto the table.

>  She wanted the most of Lily's, too.
> "Can I take a nap?" Lily asked.
> "OK, but you have to carry the muffed.
> She put the muffed on the shelf and gave it to Lily. Lily hugged it and smiled.
> "That's a nice muffed, Lily," she said.
> They sat on the table and ate their snacks with the

Review: 1 / 0 / 0. Malformed muffed references and identity changes replace cookies/dog situation.

## Model 43 · nucleus · sampling seed 303 · prompt 2

Ben borrowed a red scarf from his sister. He promised to bring it home before dinner.

>  Ben went to bed, but he was not very happy. He thought they were mighty.
> "Let's take the scarf away from dinner," said Ben. "I will prevent you from growling me to play the truck for dinner."
> They began to argue about the scarf. They both wanted to play. They had fun making the scarf for dinner.
> Ben saw a big ball

Review: 1 / 0 / 0. Nonsensical dinner/scarf dialogue and changing actors; promised return lost.

## Model 43 · nucleus · sampling seed 303 · prompt 3

A small turtle fell into a hole. Its friends found a rope and wanted to help.

>  One day, Amy saw a large box in the corner. It was the box's noise. It was very small. Amy thought the box was very fun. She decided to unlock the box and examine it.
> It was a little mouse. The turtle was not scared of the mouse. It was small and it had a big leak. Amy could not open the box. She tried to pinch

Review: 2 / 0 / 0. Unintroduced Amy and inconsistent box/mouse story replace rescue.

## Model 43 · nucleus · sampling seed 303 · prompt 4

Sara planted a flower in a pot. The next morning, she found the pot lying on its side.

>  She did not know what it was. She asked her mom, "What does it do with the pot?" Her mom said, "It is a igloo, Sara. It is very cold and I hope we get it."
> Sara took the soft in her hand and went to the park. She played with the flower on the swings, the slide, and the gloo. She pretended the vig

Review: 0 / 0 / 0. Pot becomes igloo and invented noun fragments derail flower situation.

## Model 43 · nucleus · sampling seed 303 · prompt 5

A cat lost the little bell from its collar. A mouse heard a ringing sound under the bed.

>  The cat was very curious and wanted to see what it was.
> The mouse's friend, the bunny, came over to see the big pot. He saw the little bell and was so excited. The mouse said, "Don't worry, I will show you a way to solve the problem. Let's play a game. We can help you find the best way to get the right bell!" The mouse was happ

Review: 2 / 1 / 1. Cat/mouse/bell situation retained; unexplained pot/game and right-bell choice weaken progression.

## Model 43 · nucleus · sampling seed 303 · prompt 6

Two children built a bridge across a stream. When they stepped onto it, one of the boards broke.

>  It was a nice towel. 
> Suddenly, an old man frowned. He was a bit nervous because he thought he must not fall. He held one of the string with his mother's hand. 
> The boy smiled and said: "Hello, I am Tommy the doll. I am feeling nervous." 
> The old man wanted to explain how nervous his stand was to get his

Review: 1 / 0 / 0. Board becomes towel; old man/boy/doll identities change.

## Model 43 · nucleus · sampling seed 303 · prompt 7

Tom was carrying a cup of milk to his grandmother. He saw a toy on the floor in front of him.

>  He picked it up and asked his mum if he could go.
> "Can I go, please?" his mum said. "No, Tom, you need to walk to the park. We need to walk and find some food and milk first."
> Tom started to walk with the toy. He felt a little envious, but he wanted a chance to have some. So he went home with the cup and showed it

Review: 2 / 0 / 1. Keeps toy, milk and Tom, but mother asks and answers her own permission question; unexplained food errand.

## Model 43 · nucleus · sampling seed 303 · prompt 8

A little owl was afraid to fly in the dark. Its mother offered to stay beside it.

>  Every day, Abnce upon a time, there was a beautiful owl who had a pink dream.
> One day, Abl's owl came to the pond and said "If I can stay here and try to try, I can reach for the delicious lake." 
> But the owl was gentle, so it scrambled up into the air. Suddenly, a fairy appeared. She did

Review: 0 / 0 / 0. Corrupted story opening and malformed owl/lake/fairy narrative; original fear and mother lost.
