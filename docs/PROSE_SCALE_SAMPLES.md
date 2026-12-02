# All prose size-comparison samples

Run `prose-scale-20260925T193853Z-39624f`. [Protocol and results](PROSE_SCALE.md).

All96 outputs; scores grammar/coherence/premise, each0–2.

## large-42 · fresh · 1

Ella put a sandwich in her bag for the walk. At lunchtime, she noticed a hungry puppy beside the path.

>  She was so excited and ran to the puppy and said, "Hello, puppy! I'm so hungry!"
> The puppy barked and wagged its tail. It was so happy to have a new friend. They played together for a long time, running and laughing. 
> The puppy was so happy to have a new friend. They played together all day long. 
> The end

Scores: 2/1/0. Puppy play is locally readable, but sandwich and puppy hunger are abandoned.

## large-42 · fresh · 2

A little fox wanted to paint a picture for his grandfather, but his brush had gone missing.

>  He looked everywhere, but he couldn't find it. He was very sad.
> He asked his friend, the wise old owl, "Have you seen my brush?" The owl said, "No, I have not seen it. I think it is in the forest."
> The fox was very sad. He wanted to help his friend. He asked the wise old owl, "What do I do?"

Scores: 2/1/1. Brush search retained with owl hint, but helper/beneficiary role shifts and progress stalls.

## large-42 · fresh · 3

Noah built a tower of wooden blocks. His younger sister accidentally knocked it over.

>  The blocks fell down and made a loud noise. The blocks fell down and the blocks fell down. The blocks fell down and the blocks were all over the floor.
> The little girl was sad and started to cry. Her mom came over and saw the mess. She was not happy. She said, "What happened, sweetie? Why did you knock over the blocks?"
> The

Scores: 2/1/2. Fallen blocks and sister reaction remain consistent despite repeated falling.

## large-42 · fresh · 4

A duck found a mitten beside the pond. She wanted to find the person who had lost it.

>  She asked her dad, "Dad, can you help me find the person who lost the mitten?"
> Her dad said, "Yes, I will help you. Let's look for it together."
> They looked around the house and found a big box. The duck was very happy. She said, "Thank you, duck! I will give you the mitten."
> The duck and the duck went

Scores: 2/0/1. Owner search begins appropriately, then box search and duck thanking itself confuse roles.

## large-42 · fresh · 5

Molly planted two seeds in separate pots. She watered one pot but forgot the other.

>  She was so excited to see what was inside. She opened the pot and saw a big, red apple. She was so happy and excited. She picked it up and took a big bite. It was so sweet and juicy! She smiled and said, "Yum! This apple is so yummy!"
> Molly wanted to try it. She took a bite and it was so sweet. She took

Scores: 2/0/0. Watering contrast replaced by apple discovery and repeated first tasting.

## large-42 · fresh · 6

A small bear promised to save a slice of cake for his friend. Then he began to feel hungry.

>  He asked his mom, "Can I have some cake, please?" His mom said, "Yes, but be careful."
> The bear was very happy and he ate the cake. He was so happy that he could save his friend. He ran to the kitchen and started to eat the cake. But then, something unexpected happened. The cake started to talk! The bear said, "I am

Scores: 2/0/0. Cake is repeatedly eaten, and saving a slice becomes saving a friend without explanation.

## large-42 · fresh · 7

The children were carrying paper boats to the stream when the wind began to blow.

>  The boats were so excited to see the water. They were so excited to see the water and the boats. 
> The boats were so excited to see the water. They ran to the stream and started to splash around. The boats were so happy to see the water and the boats. 
> The boats were so happy to see the water. They all laughed and splashed around. 
> The boats were so

Scores: 2/0/0. Children and wind problem disappear into repeated boat reactions without progression.

## large-42 · fresh · 8

A kitten climbed onto a high shelf to reach a ribbon. Now it could not get down.

>  The kitten was very sad and scared. It wanted to go back home, but it was too high for the kitten to reach.
> A little girl saw the kitten and said, "Don't worry, kitten. I will help you get down." She climbed onto the high shelf and reached up high. The kitten was so happy and said, "Thank you, little gir

Scores: 2/1/2. Girl offers relevant rescue; confused home/reach reference weakens clarity.

## large-42 · fresh · 9

Lucy wanted to read her book outside, but the sky was growing dark with rain clouds.

>  She asked her mom, "Can I read a book, please?" Her mom said, "Yes, but be careful."
> Lucy was very excited. She opened the book and started to read. She read her book and read her book. She saw a big, red ball. She wanted to play with it. She picked up the ball and started to read.
> As she read, she saw a small, sad dog

Scores: 2/1/1. Reading begins, but rain conflict ignored and ball/dog digression weakens continuity.

## large-42 · fresh · 10

A rabbit and a mouse each brought a carrot to the picnic. A third friend arrived without any food.

>  The rabbit was very excited and said, "Let's go!"
> The mouse said, "Yes, let's go!"
> They ran to the picnic and started to eat. The rabbit was so happy and said, "Yum! I love carrots!"
> The mouse said, "I love carrots too! Can I have some carrots too?"
> The mouse said, "Yes, you can have

Scores: 2/0/0. Hungry third friend lost and mouse answers its own food request.

## large-42 · fresh · 11

Owen left his boots by the back door. When it was time to go outside, one boot was missing.

>  He looked around and saw a big, dark cloud in the sky. He was so scared that he ran back to his house.
> He saw a little girl walking by. She was looking for her lost toy. She asked him, "Is this your toy?"
> The little girl looked up and saw the dark cloud. She was so scared that she ran away.

Scores: 2/0/0. Boot search replaced by cloud fright and confused lost-toy dialogue.

## large-42 · fresh · 12

A young bird practiced singing every morning. Today she wanted to sing in front of her friends.

>  She was so excited to sing and sing. She sang a song about the sun and the clouds. She sang a happy song and sang a happy song.
> The bird sang a happy song and sang a happy song. She sang a happy song and sang a happy song. She sang a happy song and sang a happy song. She sang a happy song and s

Scores: 2/1/1. Singing retained but repeated song loop never develops audience goal.

## large-42 · fresh · 13

Grace was taking a bowl of soup to her father. A chair blocked the kitchen doorway.

>  She was so excited to see it. She ran to the kitchen and grabbed the soup. She was so excited to eat it! 
> When she got to the kitchen, she saw a big bowl of soup. She was so excited! She ran to the kitchen and started to eat the soup. 
> But then, she heard a voice. It was her mom. She said

Scores: 2/0/0. Already-carried soup is repeatedly found and eaten; father and blocked doorway abandoned.

## large-42 · fresh · 14

A dog buried his favorite toy beside a tree. Later, he wanted to show it to his friend.

>  He ran to his friend, a cat named Tom.
> "Look at my bike!" said Tom. "It is so big and shiny!"
> Tom looked at the bike and said, "Wow, that's a nice bike! Can I try it too?"
> Tom said, "Yes, you can try it. But you must be careful and don't let it get hurt."
> Tom took

Scores: 2/0/0. Buried toy replaced by bike and self-directed Tom dialogue.

## large-42 · fresh · 15

Two sisters wanted to make a paper crown. They had paper and crayons, but no glue.

>  Tom was very sad. He wanted to make a crown.
> He asked his mom for help. She said, "Let's make a crown for the crown." Tom was happy. He said, "Yes, let's do it!"
> They worked together to make the crown. They put the crown on the crown and the crown on the crown. They put the crown on the crown and the c

Scores: 2/0/0. Two sisters become Tom and crowns are nested/repeated; missing glue ignored.

## large-42 · fresh · 16

A little deer was afraid of the noisy bridge. Her mother waited patiently on the other side.

>  She was very patient and always waited for the bridge to come.
> One day, the deer was walking in the forest when she saw a big, scary bear. The bear was very scared and ran away. The deer was very scared and ran away.
> The deer was very sad and scared. She wanted to go back home, but she was too scared to go back home.

Scores: 2/0/0. Waiting for bridge then unrelated bear flight abandons crossing premise.

## large-42 · old · 17

Once upon a time, a small fox found a blue box.

>  The box was very pretty. The fox wanted to show his friends the blue box. He ran to his friend, the bird, and said, "Look at my blue box! I found it!"
> The bird looked at the box and said, "Wow, that's a pretty blue box! Let's open it and see what's inside." They opened the box and found a big, red ball. The f

Scores: 2/2/2. Fox shows found box to bird and they open it to discover a ball.

## large-42 · old · 18

Mia lost her red ball in the garden. Her friend offered to help.

>  He looked around and saw a big tree with a hole in it. He thought it would be fun to hide the ball in the hole.
> Mia ran to the hole and found a small hole in the tree. She put the ball in the hole and covered it with dirt. She was very happy to see her ball getting dirty.
> But then, something unexpected happened. The hole started to shake and wiggle

Scores: 2/0/1. Missing ball is suddenly held and hidden without recovery; search goal inverted.

## large-42 · old · 19

The rain stopped, and two children went outside to look for a rainbow.

>  The rainbow was so beautiful that the children wanted to go outside and play. 
> The children ran to the rainbow and started to play. They ran around and laughed as they ran around the garden. 
> The rainbow was so beautiful that the children were so happy to see it. They ran around and laughed as they played in the rainbow. 
> The children had so much fun playing in the rain

Scores: 2/1/2. Rainbow found and play follows, with repetitive progression.

## large-42 · old · 20

A little bird wanted to cross the river, but its wing was hurt.

>  The bird was sad and didn't know what to do. It wanted to fly, but it was too small.
> A kind girl saw the bird and said, "Don't worry, little bird. I will help you." She took the bird to her house and put it on the river. The bird was very happy and said, "Thank you, kind girl!"
> The girl and

Scores: 2/0/1. Crossing problem retained weakly; injury becomes size and bird is put on river.

## large-42 · old · 21

A rabbit promised to return a borrowed umbrella before sunset.

>  He hopped around the garden, looking for something to do. He hopped around the garden, looking for something to do. He saw a big, red apple tree. He hopped over to the tree and picked it up. He hopped around the apple tree and picked it up. He hopped around the apple tree and then hopped back to his house. He was so happy to have found something so special.

Scores: 2/0/0. Umbrella promise lost; repeated tree pickup and hopping replace progression.

## large-42 · old · 22

Two friends built a small boat, but it sank when they put it in the pond.

>  Tim was very excited to see what it was.
> Tim and his friends went to the pond and saw a big frog. The frog was hopping around and making a lot of noise. Tim and his friends were very surprised.
> The frog said, "I am a magic frog. I can make your boat come to life!" Tim and his friends were very excited. They all play

Scores: 2/1/1. Pond and boat retained; magic frog offers change, but sunken-boat problem is weakly addressed.

## large-42 · old · 23

Nina found a seed in her pocket and decided to plant it beside the door.

>  She was so excited to see what was inside. She ran to her mom and said, "Mom, look! I found a seed!"
> Her mom smiled and said, "That's a very special seed, sweetheart. You can plant it in the garden and watch it grow."
> The next day, the sun was shining and the sky was blue. The sun was shining and the birds were singing.

Scores: 2/1/1. Seed and planting advice retained, but repeated weather replaces progress.

## large-42 · old · 24

A young bear heard a strange noise outside its cave and went to investigate.

>  He saw a little bird flying around and he was very curious. He walked closer and saw a big, friendly bear. The bear was very friendly and said, "Hello, bear! I'm here to help you."
> The bear said, "Hello, little bear. I'm a bear. I'm a bear. I'm a bear. I'm a bear. I'm

Scores: 2/0/1. Investigation retained briefly, then bear identities and repeated self-description lose progression.

## large-43 · fresh · 1

Ella put a sandwich in her bag for the walk. At lunchtime, she noticed a hungry puppy beside the path.

>  She ran to the puppy and said, "Hello, puppy! Do you want to play with me?"
> The puppy looked at her and said, "Yes, I want to play with you. But I have a big bag of food. I can't open it."
> Ella was sad. She wanted to help the puppy. She said, "I can help you open the bag of food. I

Scores: 2/2/2. Hungry puppy has inaccessible food and Ella offers help opening it; a coherent alternative to using her sandwich.

## large-43 · fresh · 2

A little fox wanted to paint a picture for his grandfather, but his brush had gone missing.

>  He looked everywhere, but he could not find it. He was very sad.
> Then, he saw a big tree with a hole in it. He thought, "I can use this tree to paint my picture!" So, he started to paint the picture. He painted the picture with bright colors. He painted the picture with bright colors.
> When he was done, he showed his grandfather the picture

Scores: 2/1/2. Fox searches then substitutes a tree for painting; goal preserved but tool transition unclear and painting repeats.

## large-43 · fresh · 3

Noah built a tower of wooden blocks. His younger sister accidentally knocked it over.

>  She was very sad and started to cry.
> Her mom heard her cry and came to see what was wrong. She saw the sad face and asked what was wrong. She told her sister what happened and she said, "It's ok, son. I'm sorry I was mean to you."
> Her sister smiled and said, "It's ok, son.

Scores: 2/0/0. Mother/sister/son identities collapse and block accident disappears.

## large-43 · fresh · 4

A duck found a mitten beside the pond. She wanted to find the person who had lost it.

>  She asked her friend, the frog, "Do you know who lost this mitten?"
> The frog said, "Yes, I know. I know where it is. Follow me!" So, the duck and the frog went to a big tree. The tree had many leaves. The duck and the frog were very happy.
> But then, something unexpected happened. The tree started to sh

Scores: 2/1/1. Owner question begins correctly, but location/tree detour weakens purpose.

## large-43 · fresh · 5

Molly planted two seeds in separate pots. She watered one pot but forgot the other.

>  She was so sad and started to cry.
> Molly's mom saw her crying and asked, "Why are you crying, Molly?"
> Molly said, "I want to grow big and strong like the other seeds."
> Molly's mom smiled and said, "That's okay, Molly. You can grow big and strong like the other seeds."
> Molly was so

Scores: 2/0/0. Molly’s watering problem becomes her wanting to grow like seeds.

## large-43 · fresh · 6

A small bear promised to save a slice of cake for his friend. Then he began to feel hungry.

>  He looked around and saw a big bowl of cake on the table. He was so excited! He wanted to eat the cake, but he was too small to reach it. He tried to jump, but he couldn't reach it. He was so sad.
> He asked his friend, the bird, for help. The bird said, "I can help you get the cake." The bird flew

Scores: 2/2/1. Coherent reach obstacle and request for help, but promise to save cake is not addressed.

## large-43 · fresh · 7

The children were carrying paper boats to the stream when the wind began to blow.

>  The boats were so excited to see the boats. They were so excited to see them.
> The boats were so excited to see the boats. They were so excited to see them. They ran to the boats and started to blow them down. The boats were so happy to see the boats and the boats.
> The boats were so happy to see the boats and the boats. They all had a great time.

Scores: 2/0/0. Children become boats repeatedly reacting to boats; carrying/wind event lost.

## large-43 · fresh · 8

A kitten climbed onto a high shelf to reach a ribbon. Now it could not get down.

>  She was so scared that she started to cry.
> Suddenly, a friendly bird flew down and said, "Don't worry, I will help you get down." The bird flew up and got the ribbon for the kitten. The kitten was so happy and thanked the bird.
> The bird flew away and the kitten was safe. She was so happy

Scores: 2/0/1. Bird retrieves ribbon instead of rescuing kitten, yet kitten becomes safe without getting down.

## large-43 · fresh · 9

Lucy wanted to read her book outside, but the sky was growing dark with rain clouds.

>  She asked her mom, "Can I read my book?"
> Her mom said, "Yes, but be careful. It is very dark and can hurt you."
> Lucy was excited. She ran to the window and saw a big tree. She wanted to climb it. She started to climb the tree. She was very careful not to hurt the tree.
> But then, something bad

Scores: 2/1/1. Book/darkness briefly retained, then unexplained tree-climbing detour.

## large-43 · fresh · 10

A rabbit and a mouse each brought a carrot to the picnic. A third friend arrived without any food.

>  The rabbit was very sad and asked the mouse, "Why are you sad?"
> The mouse said, "I lost my toy car. I can't find it anywhere." The rabbit wanted to help the mouse, so he said, "I will help you find your toy car."
> The rabbit and the mouse looked for the toy car. They looked under the trees and

Scores: 2/1/0. Toy search is locally readable but picnic and hungry third friend are abandoned.

## large-43 · fresh · 11

Owen left his boots by the back door. When it was time to go outside, one boot was missing.

>  He looked everywhere, but he couldn't find it. He was very sad.
> He looked everywhere, but he couldn't find it. He looked under the bed, in the closet, and in the closet. He couldn't find it anywhere. He was very sad.
> Then, he saw a big, friendly dog. The dog had the boot in its mouth! The dog had taken it to

Scores: 2/1/2. Boot search and dog discovery preserve premise, with repetitive searching.

## large-43 · fresh · 12

A young bird practiced singing every morning. Today she wanted to sing in front of her friends.

>  She sang a beautiful song and sang a song. Everyone in the town clapped and cheered. 
> The young bird was so happy. She sang a song and sang a song. Everyone clapped and cheered. The young bird was so happy that she sang a song. 
> The young bird sang a song and the young bird sang. Everyone clapped and cheered. The

Scores: 2/1/2. Singing to an audience succeeds but applause/song loop limits progression.

## large-43 · fresh · 13

Grace was taking a bowl of soup to her father. A chair blocked the kitchen doorway.

>  She was so excited to see what was inside.
> When she opened the door, she saw a big, scary monster. The monster was very scary and scary. Grace was scared and started to cry.
> The monster was very scared and ran away. Grace was so scared that she ran away. She never saw her father again.

Scores: 2/1/0. Monster encounter locally readable but soup delivery and blocked doorway disappear.

## large-43 · fresh · 14

A dog buried his favorite toy beside a tree. Later, he wanted to show it to his friend.

>  He ran to the tree and started to climb it. He was very excited to see the brave dog.
> When he got to the top, he saw a big bird. The bird was very nice and wanted to play with the dog. The dog was scared and ran away. Later, the dog came back with a big bone. The bird was sad and scared.
> Later, the bird

Scores: 2/0/0. Toy retrieval becomes tree climb, self reference and unexplained fear/bone transitions.

## large-43 · fresh · 15

Two sisters wanted to make a paper crown. They had paper and crayons, but no glue.

>  They were very sad and angry.
> "Let's make a paper crown!" Tom said. He grabbed a paper crown and started to make a paper crown.
> "No, Tom, don't make a crown!" said his friend. He pushed the crown and made a paper crown.
> "I don't know, Tom. Let's make a paper crown!" said his friend. They worked together

Scores: 2/0/1. Crown making retained, but existing crowns become materials and opposing instructions shift; glue problem ignored.

## large-43 · fresh · 16

A little deer was afraid of the noisy bridge. Her mother waited patiently on the other side.

>  She was so excited to see the bridge that she couldn't wait to see what it was.
> When the bridge was over, the little deer was so excited. She ran to the bridge and started to climb. She was so excited to see the bridge that she couldn't wait to see what it was.
> When she got to the bridge, she saw that it was a big, scary mon

Scores: 2/0/1. Fear abruptly reverses to excitement; bridge status and repeated arrival are confused.

## large-43 · old · 17

Once upon a time, a small fox found a blue box.

>  The box was very pretty and shiny. The fox wanted to show his friend, the bird. He ran to the bird and said, "Look at this blue box! It is so pretty!"
> The bird looked at the box and said, "Wow! That is a nice box! Let's open it and see what's inside." The fox was very happy. They opened the box

Scores: 2/2/2. Fox shows box to bird and they open it together.

## large-43 · old · 18

Mia lost her red ball in the garden. Her friend offered to help.

>  Mia was very happy and said, "Thank you, Mia! You are a good friend."
> Mia smiled and said, "You're welcome, Mia. I'm glad you're here. I'm glad you're here."
> Mia smiled and said, "Thank you, Mia. You're a good friend."
> Mia and Mia played together in the garden. They had a lot of fun. Mia was

Scores: 2/0/0. Mia repeatedly thanks and answers herself; lost ball is abandoned.

## large-43 · old · 19

The rain stopped, and two children went outside to look for a rainbow.

>  They saw a big rainbow in the sky and they were so excited. They ran to the rainbow and started to jump in. 
> The rainbow was so beautiful that the children couldn't believe it. They ran around and jumped in the rainbow. They laughed and laughed as they watched the rainbow. 
> The rainbow was so beautiful that the children couldn't believe it. They ran around

Scores: 2/1/2. Rainbow found and enjoyed in fantasy play, with repeated reactions.

## large-43 · old · 20

A little bird wanted to cross the river, but its wing was hurt.

>  It was very sad and couldn't fly. 
> The little bird asked its friend, the wise old owl, for help. The owl said, "I can help you. I will take you to the river and make sure you are safe."
> The little bird was very happy. It thanked the wise old owl and the little bird. They worked together to make the river safe and sound

Scores: 2/1/1. Injured bird asks owl for help, but thanks itself and goal shifts to making river safe.

## large-43 · old · 21

A rabbit promised to return a borrowed umbrella before sunset.

>  He was so excited to go outside and explore the world. 
> The rabbit hopped and hopped until he came to a big tree. He was so excited to see what was inside. He hopped around the tree and saw a beautiful flower. He was so happy and he wanted to show it to his friends. 
> He hopped around the tree and hopped around the flower. He was so happy to see the flower

Scores: 2/1/0. Locally readable flower exploration repeats and abandons umbrella promise.

## large-43 · old · 22

Two friends built a small boat, but it sank when they put it in the pond.

>  They were very happy and proud of their boat. They wanted to sail it to the other children in the pond.
> One day, they decided to sail their boat to the pond. They put on their boats and boots and went to the pond. They sailed their boat and sailed their boat. They sailed their boat and sailed their boat.
> But then, something unexpected happ

Scores: 2/0/1. Sunken boat sails without recovery; put-on boats and repeated sailing are confused.

## large-43 · old · 23

Nina found a seed in her pocket and decided to plant it beside the door.

>  She was so excited to see what was inside. She put the seed in the sun and waited for it to grow.
> When the seed grew, it grew bigger and bigger. It was so big that it filled the whole room. Nina was so happy to see it. She wanted to show it to her friends.
> But then, something unexpected happened. The seed started to grow and grow! It g

Scores: 2/1/2. Seed grows and Nina wants to show friends; repeated growth weakens progression, fantasy scale is not itself an error.

## large-43 · old · 24

A young bear heard a strange noise outside its cave and went to investigate.

>  It was a big, scary monster! The bear was scared and ran away. The bear was very scared and ran away. The bear was very scared and ran away. The bear was very sad and scared. He never saw the monster again.

Scores: 2/1/2. Noise investigation becomes monster encounter and escape; repeated fleeing weakens progression.

## small-42 · fresh · 1

Ella put a sandwich in her bag for the walk. At lunchtime, she noticed a hungry puppy beside the path.

>  She was so excited and ran over to the puppy and asked if she could have it. 
> The puppy said yes and gave her a big hug. She said, "I'm so happy to have this hungry puppy. I'm so glad I found it!"
> The puppy smiled and said, "That's a very nice puppy. I'm so glad you like it."
> The puppy

Scores: 2/0/0. Hungry puppy becomes a speaker discussing another puppy; sandwich and feeding opportunity lost.

## small-42 · fresh · 2

A little fox wanted to paint a picture for his grandfather, but his brush had gone missing.

>  He was very sad and started to cry. His mom saw him crying and asked, "Why are you crying, little fox?"
> The fox said, "I'm sorry, I was just playing a game. I was looking for my grandfather's brush. I'm sorry I was so sad." The fox smiled and said, "It's okay,

Scores: 2/0/1. Brush search retained but playing-game apology and self-reassurance confuse purpose and roles.

## small-42 · fresh · 3

Noah built a tower of wooden blocks. His younger sister accidentally knocked it over.

>  She was very sad and started to cry. Her mom heard her cry and came to help. She said, "What's wrong, sweetheer?"
> Her mom said, "I'm sorry, my sweetie. I'm sorry. I didn't mean to make you sad. I'm sorry I was mean to you."
> Her mom said, "It's okay,

Scores: 2/0/0. Mother apologizes and responds to herself; accident and Noah disappear.

## small-42 · fresh · 4

A duck found a mitten beside the pond. She wanted to find the person who had lost it.

>  She asked her mom, "Can you help me find the person who lost the mitten?" Her mom said, "Yes, I will help you."
> They looked everywhere for the mitten. They looked under the bed, behind the door, and in the closet. Finally, they found the person who lost the mitten. The person was very happy and said, "Thank you, duck!"

Scores: 2/0/1. Search changes from missing owner to already-found mitten; eventual owner appears without coherent search.

## small-42 · fresh · 5

Molly planted two seeds in separate pots. She watered one pot but forgot the other.

>  She was so happy that she had to give it a try. She watered the seeds and watered them every day.
> One day, Molly was walking in the garden when she saw a big, dark cloud. She was scared and started to cry. She wanted to help her mom, so she ran to the cloud and gave it a big hug. She said, "I'm sorry

Scores: 2/0/0. Two-pot difference disappears; cloud/mother/hug sequence has unstable motivation.

## small-42 · fresh · 6

A small bear promised to save a slice of cake for his friend. Then he began to feel hungry.

>  He wanted to eat the cake, but he was too small. He tried to reach the cake, but he was too small. He felt sad and started to cry.
> His friend, a little bird, saw him crying. The bird flew down and said, "Why are you crying, little bear?"
> The little bear said, "I'm sor

Scores: 2/1/1. Hunger and cake retained, but promised saving becomes repeated reach obstacle.

## small-42 · fresh · 7

The children were carrying paper boats to the stream when the wind began to blow.

>  The children were very excited. They ran around the stream and the boats. They were so happy to see the boats blowing. 
> The children ran around the stream and the boats were having fun. They laughed and laughed as they watched the boats blow blow. The children were so happy to see the boats blow blow blow blow blow blow blow b

Scores: 1/0/1. Boat and wind remain, but repeated blow phrases collapse into a loop.

## small-42 · fresh · 8

A kitten climbed onto a high shelf to reach a ribbon. Now it could not get down.

>  Amy was sad and started to cry. She looked around and saw a big tree. She thought, "I can help the tree!"
> Amy's mom came and saw the tree. She said, "Don't worry, Amy. I will help you get down." She picked up the tree and put it on the tree. The tree was very happy and thanked Amy.
> Amy and her mom went

Scores: 2/0/0. Stranded kitten becomes Amy/tree; tree is picked up and put on itself.

## small-42 · fresh · 9

Lucy wanted to read her book outside, but the sky was growing dark with rain clouds.

>  She was scared, but she knew it was important to be careful. She ran outside and saw a big tree with a hole in it. She thought it would be fun to climb the tree.
> As she climbed higher, she saw a little bird. The bird was singing a beautiful song. Lucy wanted to be friends with the bird, so she said, "Hi, bird

Scores: 2/1/0. Tree and bird scene locally readable but reading and rain conflict abandoned.

## small-42 · fresh · 10

A rabbit and a mouse each brought a carrot to the picnic. A third friend arrived without any food.

>  The rabbit was very excited and said, "I want to eat this carrot!"
> The mouse said, "No, I want to eat this carrot!" The mouse was sad and said, "No, I want to eat this carrot."
> The rabbit was sad and said, "I want to eat this carrot, but I can't reach it." The mouse said, "I can help you,

Scores: 2/0/0. Two available carrots become disputed unreachable carrot; hungry third friend lost.

## small-42 · fresh · 11

Owen left his boots by the back door. When it was time to go outside, one boot was missing.

>  He looked around and saw a big, dark cloud. He was so excited to see what it was.
> He ran to the door and opened it. Inside, he found a big, dark cloud. He was so excited! He ran to the door and opened it. Inside, he found a big, friendly dog. The dog was so happy to see him. He said, "Hi, I'm

Scores: 2/0/0. Repeated door openings reveal cloud then dog; missing boot abandoned.

## small-42 · fresh · 12

A young bird practiced singing every morning. Today she wanted to sing in front of her friends.

>  She was so excited to see her friends singing and singing. She sang a song and sang a happy song. 
> The young bird sang a happy song and sang a happy song. Everyone clapped and cheered for her. The young bird felt so proud of herself. She flew around her and sang a happy song. 
> The young bird sang a happ

Scores: 2/1/2. Bird sings to audience and receives applause, but repeated singing and unclear self reference weaken progression.

## small-42 · fresh · 13

Grace was taking a bowl of soup to her father. A chair blocked the kitchen doorway.

>  She was so excited to see it. She ran to the kitchen and opened the door. Inside, she saw a big, yummy cake. She was so excited to eat it.
> Suddenly, the cake started to shake. It was a big, yummy cake! Grace was so excited. She wanted to eat it all up. But then, she saw a big, yummy cake on

Scores: 2/0/0. Soup delivery replaced by repeated cake discoveries and shaking cake.

## small-42 · fresh · 14

A dog buried his favorite toy beside a tree. Later, he wanted to show it to his friend.

>  He ran to the tree and started to climb. He was very careful not to fall.
> When he got to the top, he saw a big bird. The bird was very hungry. The dog wanted to eat the bird. He tried to climb the tree, but he was too small. He felt sad.
> Then, a little bird came to help. The bird said, "I

Scores: 2/0/0. Dog reaches tree top then cannot climb it; buried toy and showing friend lost.

## small-42 · fresh · 15

Two sisters wanted to make a paper crown. They had paper and crayons, but no glue.

>  They were very sad and angry. They wanted to make the crown crown look nice.
> They asked their mom for help. She said, "Let's make the crown crown look nice. It is very nice and nice. We can make it look nice and nice."
> Tom and Lily nodded. They worked hard and made the crown look nice. They made the crown look

Scores: 1/1/1. Duplicated crown phrases and repetitive dialogue weaken progression; missing glue remains unaddressed.

## small-42 · fresh · 16

A little deer was afraid of the noisy bridge. Her mother waited patiently on the other side.

>  She was very excited to see the noisy bridge. She asked her mother, "What is that noisy bridge?"
> Her mother smiled and said, "That is a noisy bridge. It is a very old bridge. It is very old and dangerous. It can hurt you."
> Her mother nodded and said, "Okay, mother.

Scores: 2/0/1. Bridge retained but fear reverses and mother addresses herself as mother.

## small-42 · old · 17

Once upon a time, a small fox found a blue box.

>  The box was very pretty. The fox wanted to show the box to his friends. He ran to his friends and said, "Look at my blue box! I found a blue box!"
> His friends were happy to see the blue box. They all wanted to see it. They all took turns using the blue box. They put the blue box in the box and waited for the blue box to open.
> When the blue

Scores: 2/0/1. Box-sharing goal retained but box placed inside itself and repeated openings become incoherent.

## small-42 · old · 18

Mia lost her red ball in the garden. Her friend offered to help.

>  Mia was very happy and said, "Thank you, Mia!"
> Mia and her friend went to the garden to look for the ball. They saw a big, red ball. Mia said, "Let's play with the ball!" They ran to the ball and started to play with it.
> As they played, Mia's friend Tom came over. "What are you doing?" Tom asked. Mia said,

Scores: 2/0/1. Ball recovered but Mia thanks herself and friend references shift.

## small-42 · old · 19

The rain stopped, and two children went outside to look for a rainbow.

>  The rainbow was so bright that it started to rain. The children were so excited to see the rainbow.
> The rainbow said, "Let's go outside and play in the rainbow!" The children ran outside and ran outside. They ran and jumped in the rain. The rainbow was so beautiful that the children couldn't see the rainbow. 
> The children were so happy to see the rainbow. They ran back inside

Scores: 2/0/1. Rainbow retained but visibility contradicts itself and actions repeat.

## small-42 · old · 20

A little bird wanted to cross the river, but its wing was hurt.

>  The bird flew to the other side of the river and saw a big tree. The bird was very happy and said, "I want to cross the river!"
> The bird flew to the tree and said, "I will help you cross the river. I will be careful and not hurt you." The bird flew to the other side of the river and said, "Thank you,

Scores: 2/0/1. Injured bird crosses then wants to cross again and offers itself help.

## small-42 · old · 21

A rabbit promised to return a borrowed umbrella before sunset.

>  He was so excited to go on an adventure. He hopped around the garden and found a big, red ball. He was so excited to play with it.
> He ran around the garden and found a big, red ball. He picked it up and started to play with it. He threw the ball, and it rolled around, and then he threw it back and forth. He was so happy to see the ball.
> B

Scores: 2/1/0. Ball play readable but repetitive and unrelated to umbrella promise.

## small-42 · old · 22

Two friends built a small boat, but it sank when they put it in the pond.

>  They were so excited to see it. They put the boat in the water and watched it float in the water. They were so excited to see it.
> They sailed the boat and sailed the boat. They sailed the boat and sailed the boat. They sailed the boat and sailed the boat. They had so much fun.
> But then, something unexpected happened. The boat started to sail

Scores: 2/0/1. Sunken boat floats without repair, followed by repeated sailing.

## small-42 · old · 23

Nina found a seed in her pocket and decided to plant it beside the door.

>  She was so excited to see what was inside. She asked her mom, "What is this?" Her mom said, "It's a seed. It's a seed."
> Nina was so excited. She wanted to see what was inside the seed. She asked her mom, "What is this seed?" Her mom said, "It is a seed. It is a seed. It is a seed."
> Nina

Scores: 2/0/1. Seed retained but repeated identification replaces planting and meaningful progress.

## small-42 · old · 24

A young bear heard a strange noise outside its cave and went to investigate.

>  As the noise came from the cave, the bear saw a big, friendly bear. The bear was very scared and ran away. The bear was scared and ran away. The bear was so scared that he ran away. The bear was safe and the bear was safe. The bear was happy to be safe and he thanked the bear for his help.

Scores: 2/0/1. Investigation briefly retained but noise location shifts and help is thanked without occurring.

## small-43 · fresh · 1

Ella put a sandwich in her bag for the walk. At lunchtime, she noticed a hungry puppy beside the path.

>  She was so excited and wanted to take it home.
> But when she got home, she saw a big, scary monster. It was very loud and scary. She was scared and ran away.
> The monster was very scared and ran away. She never got home and she never got home. She was very sad and scared.

Scores: 2/0/0. Hungry puppy is abandoned and arriving home contradicts never getting home.

## small-43 · fresh · 2

A little fox wanted to paint a picture for his grandfather, but his brush had gone missing.

>  He was very sad and didn't know what to do.
> Then, he heard a voice. It was his grandfather. He looked around and saw a little bird with a hurt wing. The bird was so sad that he couldn't fly anymore. The little bird felt bad for the bird and wanted to help.
> The little bird flew up to

Scores: 2/0/0. Missing brush abandoned for injured bird that helps itself and then flies.

## small-43 · fresh · 3

Noah built a tower of wooden blocks. His younger sister accidentally knocked it over.

>  She said, "Oh no, what did you do?"
> His sister said, "I'm sorry, I didn't mean to knock it over. I just wanted to play."
> His sister smiled and said, "It's okay, sweetheart. I'm glad you're here. Let's play together."
> So, His sister and his sister played with the blocks and built a

Scores: 2/0/1. Block accident retained, but sister apologizes and replies to herself; Noah disappears.

## small-43 · fresh · 4

A duck found a mitten beside the pond. She wanted to find the person who had lost it.

>  So, she asked her dad for help. Her dad said, "Yes, I will help you find your lost mitten."
> They looked everywhere for the mitten. They looked under the bed, behind the door, and in the closet. But they could not find it. The duck was very sad. She wanted to find the mitten.
> Then, something unexpected happened. A big

Scores: 2/0/1. Already-found mitten becomes duck’s missing mitten; owner search inverted.

## small-43 · fresh · 5

Molly planted two seeds in separate pots. She watered one pot but forgot the other.

>  She was very sad and started to cry.
> Molly's mom saw her crying and asked, "Why are you sad, Molly?"
> Molly said, "I'm sorry, Molly. I didn't know what to do." Her mom smiled and said, "It's okay, Molly. We can make a new pots together."
> Molly and her

Scores: 1/0/1. Molly addresses herself and new pots replace watering problem; malformed article/plural phrase.

## small-43 · fresh · 6

A small bear promised to save a slice of cake for his friend. Then he began to feel hungry.

>  He looked around and saw a big bowl of cake. He thought it was so cute and he wanted to eat it. 
> He asked his friend, the bird, "Can I have some cake, please?" The bird said, "Yes, you can have some cake. But be careful, it might be too hurt."
> The bird was so happy that he ate the cake. He

Scores: 1/0/0. Cake promise becomes asking permission; bird eats instead of bear and hurt phrasing is malformed.

## small-43 · fresh · 7

The children were carrying paper boats to the stream when the wind began to blow.

>  They were so excited to see the water. They were so excited to see the water.
> "Let's go and see the water!" said the children.
> "OK!" said the children.
> They ran to the stream and started to swim. The children laughed and laughed.
> "Let's go to the stream!" said the children.
> The children ran to the stream and started to swim. They swam and swam until they

Scores: 2/0/0. Children repeatedly arrive at stream and swim; boats and wind are abandoned.

## small-43 · fresh · 8

A kitten climbed onto a high shelf to reach a ribbon. Now it could not get down.

>  The kitten was sad and scared. 
> A little girl saw the kitten and asked, "Why are you sad?" The kitten said, "I want to reach the ribbon, but I can't reach it." The little girl thought for a moment and said, "I can help you get the ribbon."
> The little girl climbed up the high shelf and got

Scores: 2/1/1. Ribbon retrieval is locally coherent but getting down is replaced by reaching ribbon.

## small-43 · fresh · 9

Lucy wanted to read her book outside, but the sky was growing dark with rain clouds.

>  She was so excited that she couldn't wait to read it.
> Suddenly, she heard a voice. It was her mom. She looked around and saw a little girl standing in the corner. She was so surprised that she couldn't believe her eyes. She asked her mom, "What is that?"
> Her mom smiled and said, "That is a book. It is a book that can

Scores: 2/0/1. Book mentioned but girl, mother and book references become confused; rain conflict lost.

## small-43 · fresh · 10

A rabbit and a mouse each brought a carrot to the picnic. A third friend arrived without any food.

>  He was so excited to see the carrot! He ran to the picnic and started to dig. 
> The rabbit was so excited to see the carrot! He ran around the picnic and started to dig. He dug and dug until he was tired. 
> The rabbit was so happy that he had found the carrot. He had found a special place to rest. He was so

Scores: 2/0/0. Available carrots become a repeated digging discovery and foodless friend disappears.

## small-43 · fresh · 11

Owen left his boots by the back door. When it was time to go outside, one boot was missing.

>  He looked around and saw a big, red ball. He was so excited that he ran to get it.
> He ran to the door and tried to open it. But it was too hard for him. He tried and tried, but he couldn't open it. He was so sad that he couldn't open it.
> Then, a little girl came out of the door. She saw him and asked,

Scores: 2/1/0. Door obstacle and possible helper form local progression, but missing boot disappears.

## small-43 · fresh · 12

A young bird practiced singing every morning. Today she wanted to sing in front of her friends.

>  She flew around the park, looking for a place to sing.
> Suddenly, she heard a voice. It was her friend, the bird. The bird said, "Hello, young bird! I'm singing a song. I'm singing a song!"
> The young bird was so surprised. She asked the bird, "Can I sing with you?"
> The bird said

Scores: 2/2/2. Bird seeks a singing place, meets friend and asks to sing together.

## small-43 · fresh · 13

Grace was taking a bowl of soup to her father. A chair blocked the kitchen doorway.

>  She was so excited to get it.
> "What is that?" she asked.
> "It's a soup!" said her mother.
> "It's a soup, soup," said her mother.
> "Let's go and get it!" said her mother.
> So they went to the kitchen and got the soup. It was very hot and soft. It was soft and warm.
> "Mommy, can

Scores: 2/0/1. Already-carried soup is identified and collected again; doorway and delivery goal lost.

## small-43 · fresh · 14

A dog buried his favorite toy beside a tree. Later, he wanted to show it to his friend.

>  He went to the park and saw his friend, a little bird named Tweet. Tweet was sad because he lost his toy bird.
> "Hi, Tweet!" said the bird. "I want to help you find your toy bird." Tweet was happy and said, "Thank you, bird!" They looked for the toy bird together.
> They looked under the tree, behind the

Scores: 2/0/0. Dog’s buried toy becomes bird’s missing toy; bird addresses itself as Tweet.

## small-43 · fresh · 15

Two sisters wanted to make a paper crown. They had paper and crayons, but no glue.

>  They were very sad.
> "Let's make a paper crown!" Tom said. "We can make a paper crown."
> "OK!" Lily said. "But we have to be careful. The paper crown is not for you."
> They started to make a paper crown. They made a paper crown and a pink crown. They made a paper crown and a pink crown. They made a paper crown

Scores: 2/1/1. Crown making continues repetitively; missing glue constraint is ignored.

## small-43 · fresh · 16

A little deer was afraid of the noisy bridge. Her mother waited patiently on the other side.

>  She was very careful not to get too close to the bridge.
> One day, the little deer was walking through the forest when she saw a big, scary monster. The monster was scared and ran away. The little deer was scared and ran away.
> The little deer was very sad and scared. She wanted to go home, but she was too scared to

Scores: 2/1/0. Locally readable monster encounter abandons bridge and waiting mother.

## small-43 · old · 17

Once upon a time, a small fox found a blue box.

>  The fox was very curious and wanted to see what was inside. So, he opened the box and found a big, shiny ball. He was very happy and wanted to play with it.
> The fox tried to open the box, but it was too hard. He tried and tried, but the box would not open. He felt sad and wanted to find a way to open the box. He asked

Scores: 2/0/1. Box opens and yields ball, then cannot be opened without explanation.

## small-43 · old · 18

Mia lost her red ball in the garden. Her friend offered to help.

>  She was very excited and said, "Let's go to the park and play with my ball!"
> The girl was excited and said, "Yes, let's go!" They ran to the park and started to play. The girl was very happy and said, "Thank you, Mia!"
> But then, something unexpected happened. The girl's red ball started to bounce up and down. Mia was sad and said

Scores: 2/0/1. Lost ball becomes available for park play without recovery.

## small-43 · old · 19

The rain stopped, and two children went outside to look for a rainbow.

>  They saw a big tree with a lot of colorful flowers. The children were so happy to see the rainbow.
> "Let's go inside and get the rainbow!" said the children.
> The children ran to the tree and started to climb. They saw a big, red ball. The children started to play with the ball.
> "Let's play catch!" said the children.
> The children ran after the ball, but the ball was too fast

Scores: 2/0/1. Rainbow becomes tree then ball without coherent transition.

## small-43 · old · 20

A little bird wanted to cross the river, but its wing was hurt.

>  It felt sad and wanted to find a way to help the bird.
> The little bird flew around the river and saw a big fish. The fish was very strong and could swim very fast. The little bird was scared, but it wanted to help the fish.
> The little bird flew up to the fish and said, "Don't worry, little bird. I

Scores: 2/0/1. Injured bird flies, changes helper/beneficiary and calls fish little bird.

## small-43 · old · 21

A rabbit promised to return a borrowed umbrella before sunset.

>  He was so excited to go and play with it. He ran around the garden, looking for the most beautiful butterflies. 
> Suddenly, he heard a loud noise. It was a big, scary monster! The monster was scared and ran away. He was scared and ran away.
> The rabbit was so scared that he ran away. He never returned to the garden again.

Scores: 2/1/0. Monster escape is readable but umbrella return and deadline are abandoned.

## small-43 · old · 22

Two friends built a small boat, but it sank when they put it in the pond.

>  They were so excited to see it. They wanted to see it up close, so they started to fight.
> Suddenly, a big storm came. The wind blew and the wind blew harder. The boat and the boat were scared. They didn't know what to do.
> Then, a big wind came and blew the boat away. The boat and the boat were safe.

Scores: 2/0/1. Boat retained but friends become boats and unexplained fight/storm/safety changes undermine continuity.

## small-43 · old · 23

Nina found a seed in her pocket and decided to plant it beside the door.

>  She watered it and waited for the seed to grow. 
> When she woke up, she was so excited to see the seed. She ran to the seed and started to plant it. She watered it every day and it grew so big that it made her very happy. 
> The seed was so excited that she couldn't wait to show it to her friends. She ran to the seed and

Scores: 2/0/1. Seed planting/growth retained but seed becomes actor showing itself and chronology shifts.

## small-43 · old · 24

A young bear heard a strange noise outside its cave and went to investigate.

>  It was a big, scary monster! The monster was scared and ran away.
> The bear was scared and started to cry. He was scared and ran away. He was so scared that he ran away.
> The bear was very sad and scared. He had no friends to play with. The bear was never seen again.

Scores: 2/1/2. Investigation reveals monster and bear flees, but repetition and abrupt isolation weaken plot.
