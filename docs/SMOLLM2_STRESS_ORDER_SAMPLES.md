# Frozen stress check: order

## Seed42, baseline, question1

Nora, Sam, and Leo are in the office. Nora is carrying the key and the hat. Nora hands the key to Sam. Sam walks to the bedroom. Sam puts the key down in the bedroom. Leo walks to the bathroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, baseline, question2

Nora, Sam, and Leo are in the office. Nora is carrying the key and the hat. Nora hands the key to Sam. Sam walks to the bedroom. Sam puts the key down in the bedroom. Leo walks to the bathroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed42, reordered, question3

Nora, Sam, and Leo are in the office. Nora is carrying the key and the hat. Leo walks to the bathroom. Nora hands the key to Sam. Sam walks to the bedroom. Sam puts the key down in the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, reordered, question4

Nora, Sam, and Leo are in the office. Nora is carrying the key and the hat. Leo walks to the bathroom. Nora hands the key to Sam. Sam walks to the bedroom. Sam puts the key down in the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Sam

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['sam']}

## Seed42, baseline, question5

Maya, Nora, and Ben are in the kitchen. Maya is carrying the book and the ball. Maya hands the book to Nora. Nora walks to the garden. Ben walks to the office. Maya walks to the office.
Where is the book now? Reply with only the room name.

Expected: garden

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed42, baseline, question6

Maya, Nora, and Ben are in the kitchen. Maya is carrying the book and the ball. Maya hands the book to Nora. Nora walks to the garden. Ben walks to the office. Maya walks to the office.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed42, reordered, question7

Maya, Nora, and Ben are in the kitchen. Maya is carrying the book and the ball. Ben walks to the office. Maya hands the book to Nora. Maya walks to the office. Nora walks to the garden.
Where is the book now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, reordered, question8

Maya, Nora, and Ben are in the kitchen. Maya is carrying the book and the ball. Ben walks to the office. Maya hands the book to Nora. Maya walks to the office. Nora walks to the garden.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed42, baseline, question9

Ava, Sam, and Leo are in the bathroom. Ava is carrying the ball and the hat. Ava hands the ball to Sam. Sam walks to the bedroom. Sam puts the ball down in the bedroom. Leo walks to the garden.
Where is the ball now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, baseline, question10

Ava, Sam, and Leo are in the bathroom. Ava is carrying the ball and the hat. Ava hands the ball to Sam. Sam walks to the bedroom. Sam puts the ball down in the bedroom. Leo walks to the garden.
Who is carrying the ball now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed42, reordered, question11

Ava, Sam, and Leo are in the bathroom. Ava is carrying the ball and the hat. Leo walks to the garden. Ava hands the ball to Sam. Sam walks to the bedroom. Sam puts the ball down in the bedroom.
Where is the ball now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, reordered, question12

Ava, Sam, and Leo are in the bathroom. Ava is carrying the ball and the hat. Leo walks to the garden. Ava hands the ball to Sam. Sam walks to the bedroom. Sam puts the ball down in the bedroom.
Who is carrying the ball now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed42, baseline, question13

Maya, Nora, and Sam are in the hall. Maya is carrying the coin and the book. Maya hands the coin to Nora. Nora walks to the office. Sam walks to the kitchen. Maya walks to the kitchen.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed42, baseline, question14

Maya, Nora, and Sam are in the hall. Maya is carrying the coin and the book. Maya hands the coin to Nora. Nora walks to the office. Sam walks to the kitchen. Maya walks to the kitchen.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed42, reordered, question15

Maya, Nora, and Sam are in the hall. Maya is carrying the coin and the book. Sam walks to the kitchen. Maya hands the coin to Nora. Maya walks to the kitchen. Nora walks to the office.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed42, reordered, question16

Maya, Nora, and Sam are in the hall. Maya is carrying the coin and the book. Sam walks to the kitchen. Maya hands the coin to Nora. Maya walks to the kitchen. Nora walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed42, baseline, question17

Ben, Ava, and Sam are in the bedroom. Ben is carrying the ball and the hat. Ben hands the ball to Ava. Ava walks to the garden. Ava puts the ball down in the garden. Sam walks to the kitchen.
Where is the ball now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, baseline, question18

Ben, Ava, and Sam are in the bedroom. Ben is carrying the ball and the hat. Ben hands the ball to Ava. Ava walks to the garden. Ava puts the ball down in the garden. Sam walks to the kitchen.
Who is carrying the ball now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed42, reordered, question19

Ben, Ava, and Sam are in the bedroom. Ben is carrying the ball and the hat. Sam walks to the kitchen. Ben hands the ball to Ava. Ava walks to the garden. Ava puts the ball down in the garden.
Where is the ball now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, reordered, question20

Ben, Ava, and Sam are in the bedroom. Ben is carrying the ball and the hat. Sam walks to the kitchen. Ben hands the ball to Ava. Ava walks to the garden. Ava puts the ball down in the garden.
Who is carrying the ball now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ava

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ava']}

## Seed42, baseline, question21

Ben, Ava, and Leo are in the bedroom. Ben is carrying the book and the hat. Ben hands the book to Ava. Ava walks to the kitchen. Leo walks to the hall. Ben walks to the hall.
Where is the book now? Reply with only the room name.

Expected: kitchen

Output: kitchen

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['kitchen']}

## Seed42, baseline, question22

Ben, Ava, and Leo are in the bedroom. Ben is carrying the book and the hat. Ben hands the book to Ava. Ava walks to the kitchen. Leo walks to the hall. Ben walks to the hall.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Ava

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ava']}

## Seed42, reordered, question23

Ben, Ava, and Leo are in the bedroom. Ben is carrying the book and the hat. Leo walks to the hall. Ben hands the book to Ava. Ben walks to the hall. Ava walks to the kitchen.
Where is the book now? Reply with only the room name.

Expected: kitchen

Output: kitchen

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['kitchen']}

## Seed42, reordered, question24

Ben, Ava, and Leo are in the bedroom. Ben is carrying the book and the hat. Leo walks to the hall. Ben hands the book to Ava. Ben walks to the hall. Ava walks to the kitchen.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Ava

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ava']}

## Seed42, baseline, question25

Maya, Ava, and Nora are in the hall. Maya is carrying the coin and the cup. Maya hands the coin to Ava. Ava walks to the bathroom. Ava puts the coin down in the bathroom. Nora walks to the office.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed42, baseline, question26

Maya, Ava, and Nora are in the hall. Maya is carrying the coin and the cup. Maya hands the coin to Ava. Ava walks to the bathroom. Ava puts the coin down in the bathroom. Nora walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed42, reordered, question27

Maya, Ava, and Nora are in the hall. Maya is carrying the coin and the cup. Nora walks to the office. Maya hands the coin to Ava. Ava walks to the bathroom. Ava puts the coin down in the bathroom.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed42, reordered, question28

Maya, Ava, and Nora are in the hall. Maya is carrying the coin and the cup. Nora walks to the office. Maya hands the coin to Ava. Ava walks to the bathroom. Ava puts the coin down in the bathroom.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed42, baseline, question29

Sam, Ben, and Ava are in the bathroom. Sam is carrying the hat and the coin. Sam hands the hat to Ben. Ben walks to the garden. Ava walks to the office. Sam walks to the office.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed42, baseline, question30

Sam, Ben, and Ava are in the bathroom. Sam is carrying the hat and the coin. Sam hands the hat to Ben. Ben walks to the garden. Ava walks to the office. Sam walks to the office.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed42, reordered, question31

Sam, Ben, and Ava are in the bathroom. Sam is carrying the hat and the coin. Ava walks to the office. Sam hands the hat to Ben. Sam walks to the office. Ben walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, reordered, question32

Sam, Ben, and Ava are in the bathroom. Sam is carrying the hat and the coin. Ava walks to the office. Sam hands the hat to Ben. Sam walks to the office. Ben walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed43, baseline, question1

Nora, Sam, and Leo are in the office. Nora is carrying the key and the hat. Nora hands the key to Sam. Sam walks to the bedroom. Sam puts the key down in the bedroom. Leo walks to the bathroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, baseline, question2

Nora, Sam, and Leo are in the office. Nora is carrying the key and the hat. Nora hands the key to Sam. Sam walks to the bedroom. Sam puts the key down in the bedroom. Leo walks to the bathroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, reordered, question3

Nora, Sam, and Leo are in the office. Nora is carrying the key and the hat. Leo walks to the bathroom. Nora hands the key to Sam. Sam walks to the bedroom. Sam puts the key down in the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, reordered, question4

Nora, Sam, and Leo are in the office. Nora is carrying the key and the hat. Leo walks to the bathroom. Nora hands the key to Sam. Sam walks to the bedroom. Sam puts the key down in the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, baseline, question5

Maya, Nora, and Ben are in the kitchen. Maya is carrying the book and the ball. Maya hands the book to Nora. Nora walks to the garden. Ben walks to the office. Maya walks to the office.
Where is the book now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, baseline, question6

Maya, Nora, and Ben are in the kitchen. Maya is carrying the book and the ball. Maya hands the book to Nora. Nora walks to the garden. Ben walks to the office. Maya walks to the office.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed43, reordered, question7

Maya, Nora, and Ben are in the kitchen. Maya is carrying the book and the ball. Ben walks to the office. Maya hands the book to Nora. Maya walks to the office. Nora walks to the garden.
Where is the book now? Reply with only the room name.

Expected: garden

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed43, reordered, question8

Maya, Nora, and Ben are in the kitchen. Maya is carrying the book and the ball. Ben walks to the office. Maya hands the book to Nora. Maya walks to the office. Nora walks to the garden.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed43, baseline, question9

Ava, Sam, and Leo are in the bathroom. Ava is carrying the ball and the hat. Ava hands the ball to Sam. Sam walks to the bedroom. Sam puts the ball down in the bedroom. Leo walks to the garden.
Where is the ball now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, baseline, question10

Ava, Sam, and Leo are in the bathroom. Ava is carrying the ball and the hat. Ava hands the ball to Sam. Sam walks to the bedroom. Sam puts the ball down in the bedroom. Leo walks to the garden.
Who is carrying the ball now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, reordered, question11

Ava, Sam, and Leo are in the bathroom. Ava is carrying the ball and the hat. Leo walks to the garden. Ava hands the ball to Sam. Sam walks to the bedroom. Sam puts the ball down in the bedroom.
Where is the ball now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, reordered, question12

Ava, Sam, and Leo are in the bathroom. Ava is carrying the ball and the hat. Leo walks to the garden. Ava hands the ball to Sam. Sam walks to the bedroom. Sam puts the ball down in the bedroom.
Who is carrying the ball now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, baseline, question13

Maya, Nora, and Sam are in the hall. Maya is carrying the coin and the book. Maya hands the coin to Nora. Nora walks to the office. Sam walks to the kitchen. Maya walks to the kitchen.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed43, baseline, question14

Maya, Nora, and Sam are in the hall. Maya is carrying the coin and the book. Maya hands the coin to Nora. Nora walks to the office. Sam walks to the kitchen. Maya walks to the kitchen.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed43, reordered, question15

Maya, Nora, and Sam are in the hall. Maya is carrying the coin and the book. Sam walks to the kitchen. Maya hands the coin to Nora. Maya walks to the kitchen. Nora walks to the office.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed43, reordered, question16

Maya, Nora, and Sam are in the hall. Maya is carrying the coin and the book. Sam walks to the kitchen. Maya hands the coin to Nora. Maya walks to the kitchen. Nora walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed43, baseline, question17

Ben, Ava, and Sam are in the bedroom. Ben is carrying the ball and the hat. Ben hands the ball to Ava. Ava walks to the garden. Ava puts the ball down in the garden. Sam walks to the kitchen.
Where is the ball now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, baseline, question18

Ben, Ava, and Sam are in the bedroom. Ben is carrying the ball and the hat. Ben hands the ball to Ava. Ava walks to the garden. Ava puts the ball down in the garden. Sam walks to the kitchen.
Who is carrying the ball now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, reordered, question19

Ben, Ava, and Sam are in the bedroom. Ben is carrying the ball and the hat. Sam walks to the kitchen. Ben hands the ball to Ava. Ava walks to the garden. Ava puts the ball down in the garden.
Where is the ball now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, reordered, question20

Ben, Ava, and Sam are in the bedroom. Ben is carrying the ball and the hat. Sam walks to the kitchen. Ben hands the ball to Ava. Ava walks to the garden. Ava puts the ball down in the garden.
Who is carrying the ball now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, baseline, question21

Ben, Ava, and Leo are in the bedroom. Ben is carrying the book and the hat. Ben hands the book to Ava. Ava walks to the kitchen. Leo walks to the hall. Ben walks to the hall.
Where is the book now? Reply with only the room name.

Expected: kitchen

Output: kitchen

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['kitchen']}

## Seed43, baseline, question22

Ben, Ava, and Leo are in the bedroom. Ben is carrying the book and the hat. Ben hands the book to Ava. Ava walks to the kitchen. Leo walks to the hall. Ben walks to the hall.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Ava

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ava']}

## Seed43, reordered, question23

Ben, Ava, and Leo are in the bedroom. Ben is carrying the book and the hat. Leo walks to the hall. Ben hands the book to Ava. Ben walks to the hall. Ava walks to the kitchen.
Where is the book now? Reply with only the room name.

Expected: kitchen

Output: kitchen

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['kitchen']}

## Seed43, reordered, question24

Ben, Ava, and Leo are in the bedroom. Ben is carrying the book and the hat. Leo walks to the hall. Ben hands the book to Ava. Ben walks to the hall. Ava walks to the kitchen.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Ava

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ava']}

## Seed43, baseline, question25

Maya, Ava, and Nora are in the hall. Maya is carrying the coin and the cup. Maya hands the coin to Ava. Ava walks to the bathroom. Ava puts the coin down in the bathroom. Nora walks to the office.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed43, baseline, question26

Maya, Ava, and Nora are in the hall. Maya is carrying the coin and the cup. Maya hands the coin to Ava. Ava walks to the bathroom. Ava puts the coin down in the bathroom. Nora walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, reordered, question27

Maya, Ava, and Nora are in the hall. Maya is carrying the coin and the cup. Nora walks to the office. Maya hands the coin to Ava. Ava walks to the bathroom. Ava puts the coin down in the bathroom.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed43, reordered, question28

Maya, Ava, and Nora are in the hall. Maya is carrying the coin and the cup. Nora walks to the office. Maya hands the coin to Ava. Ava walks to the bathroom. Ava puts the coin down in the bathroom.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, baseline, question29

Sam, Ben, and Ava are in the bathroom. Sam is carrying the hat and the coin. Sam hands the hat to Ben. Ben walks to the garden. Ava walks to the office. Sam walks to the office.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, baseline, question30

Sam, Ben, and Ava are in the bathroom. Sam is carrying the hat and the coin. Sam hands the hat to Ben. Ben walks to the garden. Ava walks to the office. Sam walks to the office.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed43, reordered, question31

Sam, Ben, and Ava are in the bathroom. Sam is carrying the hat and the coin. Ava walks to the office. Sam hands the hat to Ben. Sam walks to the office. Ben walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, reordered, question32

Sam, Ben, and Ava are in the bathroom. Sam is carrying the hat and the coin. Ava walks to the office. Sam hands the hat to Ben. Sam walks to the office. Ben walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}
