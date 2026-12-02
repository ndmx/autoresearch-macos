# Verified stopping training examples

Twelve independently generated training problems, not evaluation cases. Native reasoning prefix is context only; the STOP target is the closing delimiter and final answer. The corresponding CONTINUE row predicts the final64 prefix tokens from earlier context. Single unblinded audit; no claim of faithful internal reasoning.

## stopping-teacher-arithmetic-1000

All six calculations correct, including final multiplication decomposition. Noncomputational ordinal typo calls the fifth operation fourth; numeric operations and order are correct.

Prompt:
```text
Start with 78. Apply these operations in the listed order, without standard expression precedence: add 7; then multiply 6; then add 4; then add 11; then subtract 3; then multiply 12. What is the final number?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure this out step by step. So the starting number is 78, and then there are a series of operations to perform in order: add 7, multiply by 6, add 4, add 11, subtract 3, then multiply by 12. Hmm, let me write down each step one by one to make sure I don't mess up.

Starting with 78. First operation is add 7. So that would be 78 + 7. Let me calculate that. 78 plus 7 is 85. Alright, so after the first step, it's 85.

Next, multiply by 6. So 85 times 6. Hmm, let me do that. 80*6 is 480, and 5*6 is 30, so total is 480 + 30 = 510. So after the second step, it's 510.

Then add 4. So 510 + 4. That's 514. Okay, third step.

Next, add 11. So 514 + 11. Let me add those. 514 + 10 is 524, plus 1 more is 525. So 525.

Then subtract 3. So 525 - 3. That's 522. Fourth step.

Last step is multiply by 12. So 522 * 12. Hmm, let me compute that. Maybe break it down. 522 * 10 is 5220, and 522 * 2 is 1044. So adding those together, 5220 + 1044. Let's see, 5220 + 1000 is 6220, then +44 is 6264. So the final result is 6264?
```

STOP target:
```text
</think>

Answer: 6264
```

## stopping-teacher-arithmetic-1001

All seven operations correct; useful multiplication cross-checks retained.

Prompt:
```text
Start with 86. Apply these operations in the listed order, without standard expression precedence: subtract 13; then add 10; then multiply 13; then subtract 7; then multiply 15; then subtract 3; then subtract 4. What is the final number?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure this out step by step. So the starting number is 86, and then there are a series of operations to perform in order. Let me list out each step to make sure I don't miss anything.

First operation: subtract 13. Starting with 86, so 86 - 13. Let me calculate that. 86 minus 10 is 76, minus 3 more is 73. So after first step, it's 73.

Second operation: add 10. So 73 + 10. That's 83. Alright, so now it's 83.

Third operation: multiply by 13. Hmm, 83 times 13. Let me do that. Well, 80 times 13 is 1040, and 3 times 13 is 39, so total is 1040 + 39 = 1079? Wait, wait, no. Wait, 83 times 13. Maybe a better way. 83 * 10 is 830, 83 * 3 is 249, so total is 830 + 249 = 1079. Yeah, that's right. So after third step, it's 1079.

Fourth operation: subtract 7. So 1079 - 7. That's 1072. Okay.

Fifth operation: multiply by 15. So 1072 * 15. Hmm, let's break that down. 1072 * 10 is 10720, 1072 * 5 is 5360, so total is 10720 + 5360. Let me add those: 10720 + 5000 is 15720, plus 360 is 16080. So 16080? Let me check again. 1072 * 15. Well, 1072 * 15 = 1072 * (10 + 5) = 10720 + 5360 = 16080. Yes, that's correct.

Sixth operation: subtract 3. So 16080 - 3 = 16077.

Seventh operation: subtract 4. So 16077 - 4 = 16073.
```

STOP target:
```text
</think>

Answer: 16073
```

## stopping-teacher-arithmetic-1003

All six operations correct, including subtraction checked via subtract10/add3.

Prompt:
```text
Start with 75. Apply these operations in the listed order, without standard expression precedence: multiply 4; then multiply 8; then add 2; then subtract 7; then add 5; then add 6. What is the final number?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure this out step by step. So the starting number is 75, and then there are a series of operations to perform in a specific order. Let me list out the operations again to make sure I don't miss any: multiply by 4, then multiply by 8, add 2, subtract 7, add 5, and then add 6. Hmm, okay.

Let me write down each step one by one. Starting with 75.

First operation: multiply by 4. So 75 * 4. Let me calculate that. 70*4 is 280, and 5*4 is 20, so total is 280 +20=300. So after first operation, it's 300.

Second operation: multiply by 8. So 300 *8. Let me do that. 300*8 is 2400. Because 300*2=600, times 4 is 2400. Okay.

Third operation: add 2. So 2400 +2=2402.

Fourth operation: subtract 7. So 2402 -7. Let me subtract 7 from 2402. 2402 minus 7 is 2395. Because 2402 - 10 is 2392, then add 3 more, so 2395.

Fifth operation: add 5. So 2395 +5. That's 2400.

Sixth operation: add 6. So 2400 +6=2406.
```

STOP target:
```text
</think>

Answer: 2406
```

## stopping-teacher-arithmetic-1004

All seven operations correct; multiplication decomposition checks retained.

Prompt:
```text
Start with 98. Apply these operations in the listed order, without standard expression precedence: multiply 5; then subtract 12; then add 2; then add 12; then multiply 6; then add 13; then multiply 12. What is the final number?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure this out step by step. So the starting number is 98, and then there are a series of operations to perform in a specific order. Let me write down each step to make sure I don't miss anything.

First, the operations are: multiply 5, subtract 12, add 2, add 12, multiply 6, add 13, multiply 12. Wait, but the problem says "apply these operations in the listed order," so I need to go through each one in sequence. Let me list them again to be clear:

1. Multiply by 5
2. Subtract 12
3. Add 2
4. Add 12
5. Multiply by 6
6. Add 13
7. Multiply by 12

Starting with 98. Let me process each operation one by one.

Starting number: 98

First operation: Multiply by 5. So 98 * 5. Let me calculate that. 98 times 5... Well, 100*5 is 500, minus 2*5 which is 10, so 500-10=490. So after first operation, it's 490.

Second operation: Subtract 12. So 490 - 12. Let me do that. 490 - 10 is 480, minus 2 more is 478. So 478.

Third operation: Add 2. 478 + 2 = 480.

Fourth operation: Add 12. 480 + 12 = 492.

Fifth operation: Multiply by 6. So 492 * 6. Let me compute that. 500*6 is 3000, minus 8*6 which is 48, so 3000 - 48 = 2952? Wait, no. Wait, 492*6. Let me do it properly. 400*6=2400, 90*6=540, 2*6=12. So 2400+540=2940, plus 12 is 2952. Yes, that's correct.

Sixth operation: Add 13. So 2952 + 13. Let's see, 2952 + 10 is 2962, plus 3 more is 2965.

Seventh operation: Multiply by 12. So 2965 * 12. Hmm, that's a big number. Let me break it down. 2965 * 10 is 29650, plus 2965 * 2. Let's calculate that. 2965*2 is 5930. So total is 29650 + 5930. Let me add those. 29650 + 5000 is 34650, plus 930 is 35580. So the final result is 35580?
```

STOP target:
```text
</think>

Answer: 35580
```

## stopping-teacher-arithmetic-1005

All seven operations correct; native prefix clarifies ordering before final two steps.

Prompt:
```text
Start with 39. Apply these operations in the listed order, without standard expression precedence: add 8; then add 6; then add 5; then subtract 12; then multiply 3; then multiply 10; then subtract 14. What is the final number?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure this out step by step. So the starting number is 39, and then there are a series of operations to perform in order. Let me list out each step to make sure I don't miss anything.

First operation: add 8. So starting with 39, adding 8. Let me do that: 39 + 8. Hmm, 39 plus 8 is 47. Got that.

Next, add 6. So take the current number, which is 47, and add 6. 47 + 6 is 53. Alright.

Then, add 5. So 53 + 5. Let's see, 53 + 5 is 58. Yep.

Next step is subtract 12. So 58 minus 12. Let me calculate that. 58 - 12 is 46. Okay.

Then multiply by 3. So take 46 and multiply by 3. Let me do that. 46 times 3. Well, 40*3 is 120, and 6*3 is 18, so total is 138. Wait, 46*3: 40*3=120, 6*3=18, so 120+18=138. Yes, that's right.

Next operation is multiply 10. Wait, the original list says "multiply 10". Wait, but the previous step was multiplying by 3. Wait, let me check again. The operations are: add 8, add 6, add 5, subtract 12, multiply 3, multiply 10, subtract 14. So after subtracting 12, then multiply 3, then multiply 10? Wait, maybe I need to read the operations again carefully.

Wait, the original problem says: apply these operations in the listed order: add 8; then add 6; then add 5; then subtract 12; then multiply 3; then multiply 10; then subtract 14. So after subtracting 12, the next operation is multiply 3, then multiply 10? Wait, but the order is important. Let me list them again step by step.

Starting number: 39

1. Add 8: 39 + 8 = 47

2. Add 6: 47 + 6 = 53

3. Add 5: 53 + 5 = 58

4. Subtract 12: 58 - 12 = 46

5. Multiply by 3: 46 * 3 = 138

6. Multiply by 10: 138 * 10 = 1380

7. Subtract 14: 1380 - 14 = 1366
```

STOP target:
```text
</think>

Answer: 1366
```

## stopping-teacher-arithmetic-1006

All six operations correct; final addition decomposed and checked.

Prompt:
```text
Start with 35. Apply these operations in the listed order, without standard expression precedence: add 15; then multiply 7; then multiply 10; then add 11; then add 4; then add 15. What is the final number?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure this out step by step. So the starting number is 35, and then there are a series of operations to perform in a specific order. Let me write down each step to make sure I don't miss anything.

First, the operations are: add 15, then multiply by 7, then multiply by 10, then add 11, then add 4, and finally add 15. Wait, let me check the order again. The problem says "apply these operations in the listed order: add 15; then multiply 7; then multiply 10; then add 11; then add 4; then add 15." So each operation is done one after the other in that sequence.

Let me break it down step by step. Starting with 35.

1. Add 15 to 35. So 35 + 15. Let me calculate that. 35 + 15 is 50. Okay, so after the first operation, the number is 50.

2. Next operation is multiply by 7. So 50 * 7. Let me do that. 50 times 7 is 350. Hmm, 50*7 is 350? Wait, 50*7 is 350? Let me check. 50*7: 50*7 is 350? Yes, because 50*7 is 350. Okay.

3. Then multiply by 10. So 350 * 10. That's 3500. Because multiplying by 10 just adds a zero at the end. So 350*10 is 3500. Okay.

4. Next, add 11. So 3500 + 11. Let me calculate that. 3500 + 10 is 3510, plus 1 more is 3511. So 3511.

5. Then add 4. So 3511 + 4. That's 3515.

6. Finally, add 15. So 3515 + 15. Let me do that. 3515 + 15 is 3530. Because 3515 + 10 is 3525, plus another 5 is 3530.
```

STOP target:
```text
</think>

Answer: 3530
```

## stopping-teacher-tracking-1003

Correct initial positions and complete13-event sequence; cup moves porch->attic->bedroom with only unrelated moves afterward. Stop before later erroneous re-analysis.

Prompt:
```text
Initially, the book is in the porch, the cup is in the porch, the pen is in the porch, the hat is in the cellar. Move the book to the porch. Move the cup to the attic. Move the pen to the porch. Move the pen to the attic. Move the hat to the porch. Move the hat to the bedroom. Move the book to the porch. Move the pen to the porch. Move the hat to the porch. Move the cup to the bedroom. Move the book to the attic. Move the pen to the porch. Move the book to the cellar. Where is the cup now?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure this out. So, the question is about where the cup is after a series of moves. Let me go through each step one by one.

First, the initial positions: book, cup, pen are in the porch. Hat is in the cellar. Then there are several moves. Let me list them all out to keep track.

1. Move the book to the porch. But wait, the book was already there initially. So that's redundant. Maybe it's just a reminder? Or maybe it's part of the process? Not sure, but maybe it's just a list of moves, and the book was already in the porch. So maybe that's just part of the steps but not changing the position.

2. Move the cup to the attic. So cup was initially in porch, now in attic.

3. Move the pen to the porch. Pen was initially in porch, so moving it back? But then next step says move pen to attic. So pen moves from porch to attic, then back to porch? Wait, let me check again.

Wait, the moves are:

Move book to porch (already there)

Move cup to attic

Move pen to porch

Move pen to attic

Move hat to porch

Move hat to bedroom

Move book to porch

Move pen to porch

Move hat to porch

Move cup to bedroom

Move book to attic

Move pen to porch

Move book to cellar.
```

STOP target:
```text
</think>

Answer: bedroom
```

## stopping-teacher-tracking-1004

All13 state transitions correct; final event explicitly puts hat in cellar.

Prompt:
```text
Initially, the book is in the attic, the cup is in the porch, the pen is in the cellar, the hat is in the porch. Move the cup to the porch. Move the hat to the porch. Move the cup to the bedroom. Move the cup to the porch. Move the book to the bedroom. Move the cup to the attic. Move the cup to the cellar. Move the hat to the attic. Move the book to the cellar. Move the book to the attic. Move the hat to the attic. Move the book to the bedroom. Move the hat to the cellar. Where is the hat now?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure out where the hat is now. So, the initial positions are: book in attic, cup in porch, pen in cellar, hat in porch. Then there are a bunch of moves. Let me go through them step by step.

First, the initial positions:
- Book: Attic
- Cup: Porch
- Hat: Porch
- Pen: Cellar

Then the moves:

1. Move the cup to the porch. Wait, that's where it started. So no change.
2. Move the hat to the porch. But the hat was already on the porch. So still there.
3. Move the cup to the bedroom. So cup goes from Porch to Bedroom.
4. Move the cup to the porch. So now cup is back on Porch.
5. Move the book to the bedroom. Book was in Attic, now in Bedroom.
6. Move the cup to the attic. So cup is now in Attic.
7. Move the cup to the cellar. So cup is in Cellar.
8. Move the hat to the attic. Hat was in Porch, now in Attic.
9. Move the book to the cellar. Book was in Bedroom, now in Cellar.
10. Move the book to the attic. Book is now in Attic.
11. Move the hat to the attic. Hat was in Attic, so still there.
12. Move the book to the bedroom. Book is in Attic, moves to Bedroom.
13. Move the hat to the cellar. Hat was in Attic, now in Cellar.
```

STOP target:
```text
</think>

Answer: cellar
```

## stopping-teacher-tracking-1007

All13 events correctly listed; final paragraph explicitly derives pen bedroom after prior attic move. Stop before later incorrect re-analysis.

Prompt:
```text
Initially, the book is in the attic, the cup is in the cellar, the pen is in the attic, the hat is in the cellar. Move the hat to the cellar. Move the cup to the bedroom. Move the cup to the porch. Move the pen to the bedroom. Move the cup to the porch. Move the book to the cellar. Move the pen to the attic. Move the hat to the cellar. Move the book to the bedroom. Move the cup to the attic. Move the hat to the bedroom. Move the book to the attic. Move the pen to the bedroom. Where is the pen now?
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure this out. So, the question is about where the pen ends up after a series of moves. Let me go through each step carefully.

Starting with the initial positions: book in attic, cup in cellar, pen in attic, hat in cellar. Then there are a bunch of moves. Let me list them all out step by step.

1. Move the hat to the cellar. Wait, initially, the hat is in the cellar. So moving it again would be moving it to the same place? But maybe there's a typo? Wait, no, the first line says the book is in the attic, cup in cellar, pen in attic, hat in cellar. Then the next move is moving the hat to the cellar. But that's the same place. So maybe that's a mistake? Or maybe it's a typo. But maybe I should just follow the steps as given.

But let me list all the moves in order. Let me try to track the pen's position through each move.

Original positions:
- Book: Attic
- Cup: Cellar
- Pen: Attic
- Hat: Cellar

Then the moves:

1. Move hat to cellar. (Same place, so no change)
2. Move cup to bedroom.
3. Move cup to porch.
4. Move pen to bedroom.
5. Move cup to porch. (Same as before?)
6. Move book to cellar.
7. Move pen to attic.
8. Move hat to cellar. (Same as before)
9. Move book to bedroom.
10. Move cup to attic.
11. Move hat to bedroom.
12. Move book to attic.
13. Move pen to bedroom. (Wait, pen was moved to attic in step 7, then step 13 says move pen to bedroom. So now pen is in bedroom?)
```

STOP target:
```text
</think>

Answer: bedroom
```

## stopping-teacher-planning-1002

All listed edges correct; M has only K successor, M->K->L uses two edges, and absence of M->L establishes minimality. Cut before later wrong path-length claims.

Prompt:
```text
Directed roads: P -> N; N -> L; Q -> P; M -> K; P -> Q; Q -> L; K -> O; K -> L; Q -> M; N -> Q; O -> P. Find a route from M to L using the fewest roads. Roads can only be followed in the stated direction.
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure out how to get from M to L using the fewest roads. So, first, I need to understand the directed roads given. Let me list them out again to make sure I have them all:

From the problem:
- P → N
- N → L
- Q → P
- M → K
- P → Q
- Q → L
- K → O
- K → L
- Q → M
- N → Q
- O → P

Hmm, so the nodes are M, N, L, K, O, P, Q, and maybe others? Let me check. The starting point is M, and the ending point is L. So I need to find a path from M to L through these directed roads.

First, let me try to map out the possible paths. Maybe draw a graph in my mind. Let me note the connections:

Starting from M: M → K (directly). Then from K, there are K → O and K → L. From O, there's O → P. From P, there's P → N and P → Q. From N, there's N → L and N → Q. From Q, there's Q → P, Q → L, Q → M. Also, from K, there's K → L and K → O.

So, the question is how to get from M to L with the fewest roads. So, the path should be as direct as possible. Let me think of possible paths.

First, let's see if there's a direct path from M to L. But looking at the roads, M goes to K, then K to O, then O to P, then P to N, then N to L. That would be M → K → O → P → N → L. That's 5 roads. But maybe there's a shorter way.

Alternatively, from M to K, then K to L. But is there a direct path from M to L? No, because the roads are M→K, then K→L. So that's two roads. But wait, is there a path from M to L through other nodes?
```

STOP target:
```text
</think>

Answer: M,K,L
```

## stopping-teacher-planning-1003

Correct edges/path P,L,K,M,R; P only reaches L, R requires M, and no L->M shortcut, establishing four-edge minimum. Cut before later false equal-length claim.

Prompt:
```text
Directed roads: O -> K; L -> K; Q -> N; K -> M; M -> R; L -> O; K -> Q; N -> O; N -> M; P -> L. Find a route from P to R using the fewest roads. Roads can only be followed in the stated direction.
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure out how to get from P to R using the fewest roads. So, first, I need to understand the directed roads given. Let me list them out again to make sure I have them all:

From the problem:
- O → K
- L → K
- Q → N
- K → M
- M → R
- L → O
- K → Q
- N → O
- N → M
- P → L

So the nodes here are P, O, K, L, Q, N, M, R. And the arrows show the direction of the roads. The goal is to find a path from P to R with the fewest roads. Let me try to map this out.

First, I need to see if there's a direct path from P to R. Let me check the connections. P has an outgoing road to L (P → L). Then from L, there's a road to K (L → K). But then from K, there's a road to M (K → M), and then M → R. So that's a path: P → L → K → M → R. That's four roads. But wait, is there a shorter path?

Alternatively, let's see if there's another path. Let me check if there's a direct way from P to R. But according to the given roads, P only goes to L. Then from L, there's a path to K, then to M, then to R. So that's P → L → K → M → R, which is four roads. But maybe there's another route that uses fewer roads?

Wait, maybe there's a way to go from P to R through other nodes? Let me think. Let's see, maybe through Q or N? Let me check.

From P, you can go to L. Then from L, to K. Then from K, to M, then to R. That's four steps. Alternatively, is there a way to go from P to Q? Let me check. The roads are: Q → N. But how do you get to Q? From P, you can go to L, then to K, then to M, but that's not directly to Q. Wait, but there's a road from K to Q? Yes, the problem says K → Q. So if you go from K to Q, then from Q to N, then to M, but that would be longer. But maybe that's a way? Let me think.

But the problem is to find the fewest roads. So the direct path from P to R is through L, K, M, R. That's four roads. But maybe there's a shorter path? Let me check again.

Another thought: from P to L, then to K, then to M, then to R. That's four roads. But is there a way to go from P to R through other nodes? Let me see. For example, can we go from P to L to K to Q to N to M to R? That would be longer, but maybe that's possible. But that would be more roads. So not helpful.

Alternatively, is there a way to go from P to R via N? Let's see: P → L → K → M → R. But if there's another path? Let me check if there's a direct road from N to R. No, the roads are N → O and N → M. Then from M to R. So the path through M is the way.

Alternatively, is there a way from P to R via Q? Let's see: P → L → K → Q → N → M → R. That would be more roads, so not helpful. So the direct path is P → L → K → M → R, which is four roads. But maybe there's another way?

Wait, let's check if there's a cycle or something. But the problem is to find the shortest path from P to R. Let me think if there's a way to go from P to R in fewer steps. Let me see.

Another thought: from P to L, then from L to K, then from K to M, then M to R. That's four steps. But if there's a direct path from L to M? No, because the roads are L → K, K → M. So that's two steps. But maybe from L to M? No, because there's no direct road from L to M. So the path is P → L → K → M → R.
```

STOP target:
```text
</think>

Answer: P,L,K,M,R
```

## stopping-teacher-planning-1004

Correctly identifies present direct O->K road. Distinct endpoints make one edge minimal; full initial adjacency copied correctly.

Prompt:
```text
Directed roads: M -> L; Q -> M; L -> R; K -> Q; M -> P; K -> P; P -> Q; P -> N; O -> K; N -> Q; R -> L; L -> K; M -> R; O -> P; N -> K. Find a route from O to K using the fewest roads. Roads can only be followed in the stated direction.
Give your final answer on its own line as Answer: VALUE. For a route, use comma-separated node names.
```

Native context prefix:
```text
<think>
Okay, let me try to figure out how to get from O to K using the fewest roads. First, I need to understand the directed roads given. Let me list them out again to make sure I have them all:

From the problem:
- M → L
- Q → M
- L → R
- K → Q
- M → P
- K → P
- P → Q
- P → N
- O → K
- N → Q
- R → L
- L → K
- M → R
- O → P
- N → K

So the nodes are O, K, Q, M, L, R, P, N, and maybe others? Let me check. The nodes mentioned are O, K, Q, M, L, R, P, N. Are there any others? The problem says "directed roads" but maybe the nodes are only those? Let me confirm. The starting point is O, and the end is K. So I need to find a path from O to K with the fewest roads.

First, I need to find a path from O to K. Let me try to map out possible paths. Let's think step by step.

Starting at O. The roads from O are O → K (directly) and O → P (another road). So O can go to K or to P. If I take O → K directly, that's one road, but maybe there's a shorter path? Let's check.
```

STOP target:
```text
</think>

Answer: O,K
```
