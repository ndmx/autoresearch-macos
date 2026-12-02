# Frozen stress check: objects

## Seed42, single_active, question1

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Nora walks to the garden. Nora walks to the kitchen. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, single_active, question2

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Nora walks to the garden. Nora walks to the kitchen. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, single_active, question3

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Nora walks to the garden. Nora walks to the kitchen. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the key now? Reply with only the room name.

Expected: kitchen

Output: garden

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['garden']}

## Seed42, single_active, question4

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Nora walks to the garden. Nora walks to the kitchen. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Maya

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, two_grouped, question5

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Maya puts the key down in the kitchen. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, two_grouped, question6

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Maya puts the key down in the kitchen. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, two_grouped, question7

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Maya puts the key down in the kitchen. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the key now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed42, two_grouped, question8

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Maya puts the key down in the kitchen. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed42, two_interleaved, question9

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Maya puts the key down in the kitchen. Ben picks up the hat. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, two_interleaved, question10

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Maya puts the key down in the kitchen. Ben picks up the hat. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, two_interleaved, question11

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Maya puts the key down in the kitchen. Ben picks up the hat. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the key now? Reply with only the room name.

Expected: bathroom

Output: garden

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['garden']}

## Seed42, two_interleaved, question12

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Maya puts the key down in the kitchen. Ben picks up the hat. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Nora

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nora']}

## Seed42, single_active, question13

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Maya walks to the bathroom. Maya walks to the hall. Sam walks to the bathroom. Maya walks to the kitchen. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the key now? Reply with only the room name.

Expected: kitchen

Output: bathroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bathroom']}

## Seed42, single_active, question14

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Maya walks to the bathroom. Maya walks to the hall. Sam walks to the bathroom. Maya walks to the kitchen. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Sam

Output: Sam

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['sam']}

## Seed42, single_active, question15

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Maya walks to the bathroom. Maya walks to the hall. Sam walks to the bathroom. Maya walks to the kitchen. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: hall

Output: kitchen

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['kitchen']}

## Seed42, single_active, question16

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Maya walks to the bathroom. Maya walks to the hall. Sam walks to the bathroom. Maya walks to the kitchen. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Sam

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['sam']}

## Seed42, two_grouped, question17

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Ava puts the book down in the hall. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the key now? Reply with only the room name.

Expected: kitchen

Output: bathroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bathroom']}

## Seed42, two_grouped, question18

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Ava puts the book down in the hall. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Sam

Output: Sam

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['sam']}

## Seed42, two_grouped, question19

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Ava puts the book down in the hall. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed42, two_grouped, question20

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Ava puts the book down in the hall. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Sam

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['sam']}

## Seed42, two_interleaved, question21

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Ava puts the book down in the hall. Sam picks up the key. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the key now? Reply with only the room name.

Expected: kitchen

Output: bathroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bathroom']}

## Seed42, two_interleaved, question22

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Ava puts the book down in the hall. Sam picks up the key. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Sam

Output: Sam

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['sam']}

## Seed42, two_interleaved, question23

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Ava puts the book down in the hall. Sam picks up the key. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed42, two_interleaved, question24

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Ava puts the book down in the hall. Sam picks up the key. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Maya

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['maya']}

## Seed42, single_active, question25

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Maya walks to the bedroom. Maya walks to the garden. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, single_active, question26

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Maya walks to the bedroom. Maya walks to the garden. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Leo

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['leo']}

## Seed42, single_active, question27

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Maya walks to the bedroom. Maya walks to the garden. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the cup now? Reply with only the room name.

Expected: garden

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed42, single_active, question28

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Maya walks to the bedroom. Maya walks to the garden. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Leo

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['leo']}

## Seed42, two_grouped, question29

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Nora puts the cup down in the garden. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, two_grouped, question30

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Nora puts the cup down in the garden. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Leo

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['leo']}

## Seed42, two_grouped, question31

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Nora puts the cup down in the garden. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the cup now? Reply with only the room name.

Expected: office

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed42, two_grouped, question32

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Nora puts the cup down in the garden. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Leo

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['leo']}

## Seed42, two_interleaved, question33

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Nora puts the cup down in the garden. Leo picks up the key. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, two_interleaved, question34

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Nora puts the cup down in the garden. Leo picks up the key. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Leo

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['leo']}

## Seed42, two_interleaved, question35

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Nora puts the cup down in the garden. Leo picks up the key. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the cup now? Reply with only the room name.

Expected: office

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed42, two_interleaved, question36

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Nora puts the cup down in the garden. Leo picks up the key. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Maya

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['maya']}

## Seed42, single_active, question37

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Sam walks to the hall. Sam walks to the office. Ben walks to the hall. Sam walks to the bathroom. Ben walks to the bathroom. Sam walks to the hall.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed42, single_active, question38

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Sam walks to the hall. Sam walks to the office. Ben walks to the hall. Sam walks to the bathroom. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed42, single_active, question39

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Sam walks to the hall. Sam walks to the office. Ben walks to the hall. Sam walks to the bathroom. Ben walks to the bathroom. Sam walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed42, single_active, question40

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Sam walks to the hall. Sam walks to the office. Ben walks to the hall. Sam walks to the bathroom. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, two_grouped, question41

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Leo puts the cup down in the office. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: hall

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['hall']}

## Seed42, two_grouped, question42

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Leo puts the cup down in the office. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed42, two_grouped, question43

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Leo puts the cup down in the office. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: hall

Output: hall

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['hall']}

## Seed42, two_grouped, question44

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Leo puts the cup down in the office. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, two_interleaved, question45

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Leo puts the cup down in the office. Ben picks up the coin. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: hall

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['hall']}

## Seed42, two_interleaved, question46

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Leo puts the cup down in the office. Ben picks up the coin. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed42, two_interleaved, question47

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Leo puts the cup down in the office. Ben picks up the coin. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: hall

Output: hall

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['hall']}

## Seed42, two_interleaved, question48

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Leo puts the cup down in the office. Ben picks up the coin. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, single_active, question49

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Sam walks to the office. Sam walks to the garden. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed42, single_active, question50

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Sam walks to the office. Sam walks to the garden. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ava

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ava']}

## Seed42, single_active, question51

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Sam walks to the office. Sam walks to the garden. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the key now? Reply with only the room name.

Expected: garden

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed42, single_active, question52

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Sam walks to the office. Sam walks to the garden. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Ava

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ava']}

## Seed42, two_grouped, question53

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Leo puts the key down in the garden. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed42, two_grouped, question54

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Leo puts the key down in the garden. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ava

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ava']}

## Seed42, two_grouped, question55

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Leo puts the key down in the garden. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the key now? Reply with only the room name.

Expected: hall

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed42, two_grouped, question56

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Leo puts the key down in the garden. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Ava

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ava']}

## Seed42, two_interleaved, question57

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Leo puts the key down in the garden. Ava picks up the coin. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed42, two_interleaved, question58

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Leo puts the key down in the garden. Ava picks up the coin. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ava

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ava']}

## Seed42, two_interleaved, question59

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Leo puts the key down in the garden. Ava picks up the coin. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the key now? Reply with only the room name.

Expected: hall

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed42, two_interleaved, question60

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Leo puts the key down in the garden. Ava picks up the coin. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Ava

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ava']}

## Seed42, single_active, question61

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ben walks to the hall. Ben walks to the bedroom. Leo walks to the hall. Ben walks to the office. Leo walks to the office. Ben walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: office

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed42, single_active, question62

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ben walks to the hall. Ben walks to the bedroom. Leo walks to the hall. Ben walks to the office. Leo walks to the office. Ben walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Leo

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['leo']}

## Seed42, single_active, question63

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ben walks to the hall. Ben walks to the bedroom. Leo walks to the hall. Ben walks to the office. Leo walks to the office. Ben walks to the hall.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, single_active, question64

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ben walks to the hall. Ben walks to the bedroom. Leo walks to the hall. Ben walks to the office. Leo walks to the office. Ben walks to the hall.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Leo

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['leo']}

## Seed42, two_grouped, question65

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ava puts the key down in the bedroom. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: office

Output: hall

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['hall']}

## Seed42, two_grouped, question66

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ava puts the key down in the bedroom. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Leo

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['leo']}

## Seed42, two_grouped, question67

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ava puts the key down in the bedroom. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Where is the key now? Reply with only the room name.

Expected: hall

Output: hall

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['hall']}

## Seed42, two_grouped, question68

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ava puts the key down in the bedroom. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Leo

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['leo']}

## Seed42, two_interleaved, question69

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Ava puts the key down in the bedroom. Leo picks up the cup. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: office

Output: hall

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['hall']}

## Seed42, two_interleaved, question70

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Ava puts the key down in the bedroom. Leo picks up the cup. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Leo

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['leo']}

## Seed42, two_interleaved, question71

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Ava puts the key down in the bedroom. Leo picks up the cup. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Where is the key now? Reply with only the room name.

Expected: hall

Output: hall

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['hall']}

## Seed42, two_interleaved, question72

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Ava puts the key down in the bedroom. Leo picks up the cup. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Leo

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['leo']}

## Seed42, single_active, question73

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Sam walks to the bathroom. Sam walks to the kitchen. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed42, single_active, question74

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Sam walks to the bathroom. Sam walks to the kitchen. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, single_active, question75

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Sam walks to the bathroom. Sam walks to the kitchen. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the hat now? Reply with only the room name.

Expected: kitchen

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed42, single_active, question76

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Sam walks to the bathroom. Sam walks to the kitchen. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, two_grouped, question77

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Leo puts the hat down in the kitchen. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed42, two_grouped, question78

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Leo puts the hat down in the kitchen. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, two_grouped, question79

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Leo puts the hat down in the kitchen. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, two_grouped, question80

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Leo puts the hat down in the kitchen. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed42, two_interleaved, question81

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Leo puts the hat down in the kitchen. Ben picks up the book. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed42, two_interleaved, question82

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Leo puts the hat down in the kitchen. Ben picks up the book. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed42, two_interleaved, question83

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Leo puts the hat down in the kitchen. Ben picks up the book. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, two_interleaved, question84

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Leo puts the hat down in the kitchen. Ben picks up the book. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed42, single_active, question85

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Sam walks to the garden. Sam walks to the office. Nora walks to the garden. Sam walks to the bedroom. Nora walks to the bedroom. Sam walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, single_active, question86

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Sam walks to the garden. Sam walks to the office. Nora walks to the garden. Sam walks to the bedroom. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed42, single_active, question87

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Sam walks to the garden. Sam walks to the office. Nora walks to the garden. Sam walks to the bedroom. Nora walks to the bedroom. Sam walks to the garden.
Where is the cup now? Reply with only the room name.

Expected: office

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed42, single_active, question88

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Sam walks to the garden. Sam walks to the office. Nora walks to the garden. Sam walks to the bedroom. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Nora

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nora']}

## Seed42, two_grouped, question89

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Ava puts the cup down in the office. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, two_grouped, question90

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Ava puts the cup down in the office. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed42, two_grouped, question91

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Ava puts the cup down in the office. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Where is the cup now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, two_grouped, question92

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Ava puts the cup down in the office. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Nora

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nora']}

## Seed42, two_interleaved, question93

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Ava puts the cup down in the office. Nora picks up the hat. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed42, two_interleaved, question94

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Ava puts the cup down in the office. Nora picks up the hat. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed42, two_interleaved, question95

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Ava puts the cup down in the office. Nora picks up the hat. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Where is the cup now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed42, two_interleaved, question96

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Ava puts the cup down in the office. Nora picks up the hat. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

Output: Nora

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nora']}

## Seed43, single_active, question1

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Nora walks to the garden. Nora walks to the kitchen. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, single_active, question2

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Nora walks to the garden. Nora walks to the kitchen. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, single_active, question3

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Nora walks to the garden. Nora walks to the kitchen. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the key now? Reply with only the room name.

Expected: kitchen

Output: bathroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bathroom']}

## Seed43, single_active, question4

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Nora walks to the garden. Nora walks to the kitchen. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Maya

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, two_grouped, question5

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Maya puts the key down in the kitchen. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, two_grouped, question6

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Maya puts the key down in the kitchen. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_grouped, question7

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Maya puts the key down in the kitchen. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the key now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed43, two_grouped, question8

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Ben picks up the hat. Maya puts the key down in the kitchen. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed43, two_interleaved, question9

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Maya puts the key down in the kitchen. Ben picks up the hat. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, two_interleaved, question10

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Maya puts the key down in the kitchen. Ben picks up the hat. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_interleaved, question11

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Maya puts the key down in the kitchen. Ben picks up the hat. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Where is the key now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed43, two_interleaved, question12

Maya, Ben, and Nora are in the kitchen. Maya is carrying the hat and the key. Maya puts the hat down in the kitchen. Maya puts the key down in the kitchen. Ben picks up the hat. Ben picks up the key. Ben walks to the garden. Ben puts the hat down in the garden. Ben walks to the bathroom. Nora walks to the garden.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ben

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, single_active, question13

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Maya walks to the bathroom. Maya walks to the hall. Sam walks to the bathroom. Maya walks to the kitchen. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the key now? Reply with only the room name.

Expected: kitchen

Output: bathroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bathroom']}

## Seed43, single_active, question14

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Maya walks to the bathroom. Maya walks to the hall. Sam walks to the bathroom. Maya walks to the kitchen. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Sam

Output: Sam

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['sam']}

## Seed43, single_active, question15

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Maya walks to the bathroom. Maya walks to the hall. Sam walks to the bathroom. Maya walks to the kitchen. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: hall

Output: bathroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bathroom']}

## Seed43, single_active, question16

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Maya walks to the bathroom. Maya walks to the hall. Sam walks to the bathroom. Maya walks to the kitchen. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: Ava

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, two_grouped, question17

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Ava puts the book down in the hall. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the key now? Reply with only the room name.

Expected: kitchen

Output: bathroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bathroom']}

## Seed43, two_grouped, question18

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Ava puts the book down in the hall. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Sam

Output: Sam

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['sam']}

## Seed43, two_grouped, question19

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Ava puts the book down in the hall. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed43, two_grouped, question20

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Sam picks up the key. Ava puts the book down in the hall. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_interleaved, question21

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Ava puts the book down in the hall. Sam picks up the key. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the key now? Reply with only the room name.

Expected: kitchen

Output: bathroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bathroom']}

## Seed43, two_interleaved, question22

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Ava puts the book down in the hall. Sam picks up the key. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Sam

Output: Sam

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['sam']}

## Seed43, two_interleaved, question23

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Ava puts the book down in the hall. Sam picks up the key. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bathroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bathroom']}

## Seed43, two_interleaved, question24

Ava, Sam, and Maya are in the hall. Ava is carrying the key and the book. Ava puts the key down in the hall. Ava puts the book down in the hall. Sam picks up the key. Sam picks up the book. Sam walks to the bathroom. Sam puts the book down in the bathroom. Sam walks to the kitchen. Maya walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, single_active, question25

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Maya walks to the bedroom. Maya walks to the garden. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, single_active, question26

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Maya walks to the bedroom. Maya walks to the garden. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, single_active, question27

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Maya walks to the bedroom. Maya walks to the garden. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the cup now? Reply with only the room name.

Expected: garden

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, single_active, question28

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Maya walks to the bedroom. Maya walks to the garden. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Nora

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, two_grouped, question29

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Nora puts the cup down in the garden. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, two_grouped, question30

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Nora puts the cup down in the garden. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_grouped, question31

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Nora puts the cup down in the garden. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the cup now? Reply with only the room name.

Expected: office

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, two_grouped, question32

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Leo picks up the key. Nora puts the cup down in the garden. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, two_interleaved, question33

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Nora puts the cup down in the garden. Leo picks up the key. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, two_interleaved, question34

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Nora puts the cup down in the garden. Leo picks up the key. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_interleaved, question35

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Nora puts the cup down in the garden. Leo picks up the key. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Where is the cup now? Reply with only the room name.

Expected: office

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, two_interleaved, question36

Nora, Leo, and Maya are in the garden. Nora is carrying the key and the cup. Nora puts the key down in the garden. Nora puts the cup down in the garden. Leo picks up the key. Leo picks up the cup. Leo walks to the bedroom. Leo puts the key down in the bedroom. Leo walks to the office. Maya walks to the bedroom.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, single_active, question37

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Sam walks to the hall. Sam walks to the office. Ben walks to the hall. Sam walks to the bathroom. Ben walks to the bathroom. Sam walks to the hall.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed43, single_active, question38

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Sam walks to the hall. Sam walks to the office. Ben walks to the hall. Sam walks to the bathroom. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed43, single_active, question39

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Sam walks to the hall. Sam walks to the office. Ben walks to the hall. Sam walks to the bathroom. Ben walks to the bathroom. Sam walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed43, single_active, question40

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Sam walks to the hall. Sam walks to the office. Ben walks to the hall. Sam walks to the bathroom. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Ben

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['ben']}

## Seed43, two_grouped, question41

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Leo puts the cup down in the office. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: hall

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['hall']}

## Seed43, two_grouped, question42

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Leo puts the cup down in the office. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed43, two_grouped, question43

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Leo puts the cup down in the office. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: hall

Output: hall

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['hall']}

## Seed43, two_grouped, question44

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Ben picks up the coin. Leo puts the cup down in the office. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_interleaved, question45

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Leo puts the cup down in the office. Ben picks up the coin. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Where is the coin now? Reply with only the room name.

Expected: bathroom

Output: hall

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['hall']}

## Seed43, two_interleaved, question46

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Leo puts the cup down in the office. Ben picks up the coin. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed43, two_interleaved, question47

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Leo puts the cup down in the office. Ben picks up the coin. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: hall

Output: hall

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['hall']}

## Seed43, two_interleaved, question48

Leo, Ben, and Sam are in the office. Leo is carrying the coin and the cup. Leo puts the coin down in the office. Leo puts the cup down in the office. Ben picks up the coin. Ben picks up the cup. Ben walks to the hall. Ben puts the cup down in the hall. Ben walks to the bathroom. Sam walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, single_active, question49

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Sam walks to the office. Sam walks to the garden. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed43, single_active, question50

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Sam walks to the office. Sam walks to the garden. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, single_active, question51

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Sam walks to the office. Sam walks to the garden. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the key now? Reply with only the room name.

Expected: garden

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed43, single_active, question52

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Sam walks to the office. Sam walks to the garden. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Leo

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, two_grouped, question53

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Leo puts the key down in the garden. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed43, two_grouped, question54

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Leo puts the key down in the garden. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_grouped, question55

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Leo puts the key down in the garden. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the key now? Reply with only the room name.

Expected: hall

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed43, two_grouped, question56

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Ava picks up the coin. Leo puts the key down in the garden. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ava

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, two_interleaved, question57

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Leo puts the key down in the garden. Ava picks up the coin. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the coin now? Reply with only the room name.

Expected: office

Output: office

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['office']}

## Seed43, two_interleaved, question58

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Leo puts the key down in the garden. Ava picks up the coin. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the coin now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_interleaved, question59

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Leo puts the key down in the garden. Ava picks up the coin. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Where is the key now? Reply with only the room name.

Expected: hall

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed43, two_interleaved, question60

Leo, Ava, and Sam are in the garden. Leo is carrying the coin and the key. Leo puts the coin down in the garden. Leo puts the key down in the garden. Ava picks up the coin. Ava picks up the key. Ava walks to the office. Ava puts the coin down in the office. Ava walks to the hall. Sam walks to the office.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ava

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, single_active, question61

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ben walks to the hall. Ben walks to the bedroom. Leo walks to the hall. Ben walks to the office. Leo walks to the office. Ben walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: office

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, single_active, question62

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ben walks to the hall. Ben walks to the bedroom. Leo walks to the hall. Ben walks to the office. Leo walks to the office. Ben walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Leo

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['leo']}

## Seed43, single_active, question63

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ben walks to the hall. Ben walks to the bedroom. Leo walks to the hall. Ben walks to the office. Leo walks to the office. Ben walks to the hall.
Where is the key now? Reply with only the room name.

Expected: bedroom

Output: office

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['office']}

## Seed43, single_active, question64

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ben walks to the hall. Ben walks to the bedroom. Leo walks to the hall. Ben walks to the office. Leo walks to the office. Ben walks to the hall.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Leo

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['leo']}

## Seed43, two_grouped, question65

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ava puts the key down in the bedroom. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: office

Output: hall

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['hall']}

## Seed43, two_grouped, question66

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ava puts the key down in the bedroom. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, two_grouped, question67

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ava puts the key down in the bedroom. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Where is the key now? Reply with only the room name.

Expected: hall

Output: hall

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['hall']}

## Seed43, two_grouped, question68

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Leo picks up the cup. Ava puts the key down in the bedroom. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_interleaved, question69

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Ava puts the key down in the bedroom. Leo picks up the cup. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Where is the cup now? Reply with only the room name.

Expected: office

Output: hall

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['hall']}

## Seed43, two_interleaved, question70

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Ava puts the key down in the bedroom. Leo picks up the cup. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Leo

Output: Leo

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['leo']}

## Seed43, two_interleaved, question71

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Ava puts the key down in the bedroom. Leo picks up the cup. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Where is the key now? Reply with only the room name.

Expected: hall

Output: hall

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['hall']}

## Seed43, two_interleaved, question72

Ava, Leo, and Ben are in the bedroom. Ava is carrying the cup and the key. Ava puts the cup down in the bedroom. Ava puts the key down in the bedroom. Leo picks up the cup. Leo picks up the key. Leo walks to the hall. Leo puts the key down in the hall. Leo walks to the office. Ben walks to the hall.
Who is carrying the key now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, single_active, question73

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Sam walks to the bathroom. Sam walks to the kitchen. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, single_active, question74

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Sam walks to the bathroom. Sam walks to the kitchen. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, single_active, question75

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Sam walks to the bathroom. Sam walks to the kitchen. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the hat now? Reply with only the room name.

Expected: kitchen

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, single_active, question76

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Sam walks to the bathroom. Sam walks to the kitchen. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Leo

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, two_grouped, question77

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Leo puts the hat down in the kitchen. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, two_grouped, question78

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Leo puts the hat down in the kitchen. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_grouped, question79

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Leo puts the hat down in the kitchen. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, two_grouped, question80

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Ben picks up the book. Leo puts the hat down in the kitchen. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Ben

Output: Ben

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['ben']}

## Seed43, two_interleaved, question81

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Leo puts the hat down in the kitchen. Ben picks up the book. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the book now? Reply with only the room name.

Expected: bathroom

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, two_interleaved, question82

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Leo puts the hat down in the kitchen. Ben picks up the book. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the book now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_interleaved, question83

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Leo puts the hat down in the kitchen. Ben picks up the book. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, two_interleaved, question84

Leo, Ben, and Sam are in the kitchen. Leo is carrying the book and the hat. Leo puts the book down in the kitchen. Leo puts the hat down in the kitchen. Ben picks up the book. Ben picks up the hat. Ben walks to the bathroom. Ben puts the book down in the bathroom. Ben walks to the bedroom. Sam walks to the bathroom.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Ben

Output: nobody

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nobody']}

## Seed43, single_active, question85

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Sam walks to the garden. Sam walks to the office. Nora walks to the garden. Sam walks to the bedroom. Nora walks to the bedroom. Sam walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, single_active, question86

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Sam walks to the garden. Sam walks to the office. Nora walks to the garden. Sam walks to the bedroom. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed43, single_active, question87

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Sam walks to the garden. Sam walks to the office. Nora walks to the garden. Sam walks to the bedroom. Nora walks to the bedroom. Sam walks to the garden.
Where is the cup now? Reply with only the room name.

Expected: office

Output: bedroom

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['bedroom']}

## Seed43, single_active, question88

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Sam walks to the garden. Sam walks to the office. Nora walks to the garden. Sam walks to the bedroom. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: Ava

Output: Nora

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['nora']}

## Seed43, two_grouped, question89

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Ava puts the cup down in the office. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: garden

Score: {'exact': False, 'format_valid': True, 'semantic': False, 'candidates': ['garden']}

## Seed43, two_grouped, question90

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Ava puts the cup down in the office. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed43, two_grouped, question91

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Ava puts the cup down in the office. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Where is the cup now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, two_grouped, question92

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Nora picks up the hat. Ava puts the cup down in the office. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}

## Seed43, two_interleaved, question93

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Ava puts the cup down in the office. Nora picks up the hat. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Where is the hat now? Reply with only the room name.

Expected: bedroom

Output: bedroom

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['bedroom']}

## Seed43, two_interleaved, question94

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Ava puts the cup down in the office. Nora picks up the hat. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the hat now? Reply with only the person's name, or nobody.

Expected: Nora

Output: Nora

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nora']}

## Seed43, two_interleaved, question95

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Ava puts the cup down in the office. Nora picks up the hat. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Where is the cup now? Reply with only the room name.

Expected: garden

Output: garden

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['garden']}

## Seed43, two_interleaved, question96

Ava, Nora, and Sam are in the office. Ava is carrying the hat and the cup. Ava puts the hat down in the office. Ava puts the cup down in the office. Nora picks up the hat. Nora picks up the cup. Nora walks to the garden. Nora puts the cup down in the garden. Nora walks to the bedroom. Sam walks to the garden.
Who is carrying the cup now? Reply with only the person's name, or nobody.

Expected: nobody

Output: nobody

Score: {'exact': True, 'format_valid': True, 'semantic': True, 'candidates': ['nobody']}
