"""Versioned runtime writer instructions; historical training data stays unchanged."""
LEGACY = 'Continue the story in simple English. Return only the continuation, without repeating the beginning.'
EXPLICIT = '''Write the next one or two short sentences of the story in simple English.
Return only the continuation. Do not repeat the story or explain your answer.
When verified facts and valid next actions are provided, use those facts and describe every listed action once, in order. Stop when those actions are complete.
Keep each person's role, ownership, object location and available quantity consistent. Obtain missing supplies before using them. Never duplicate an object or give it to the wrong person.
Do not introduce new people, dialogue, or extra actions.'''
PROMPTS={'legacy':LEGACY,'explicit':EXPLICIT}
def system_prompt(version='legacy'):
 return PROMPTS[version]
