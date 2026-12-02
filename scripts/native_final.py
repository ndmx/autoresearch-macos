"""Separate native reasoning from final output without repairing its JSON."""
def extract_final(text,thinking):
    if not thinking:return text
    if '</think>' not in text:raise ValueError('unfinished_thinking')
    return text.rsplit('</think>',1)[1].strip()
