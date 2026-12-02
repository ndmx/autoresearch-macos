"""Ask the local frozen model a question about a caller-selected notebook."""
import argparse
import json
from pathlib import Path
from memory_agent import Notebook, MemoryTool, initial_messages, run_memory


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('notebook', type=Path)
    p.add_argument('question')
    p.add_argument('--mode', choices=['raw', 'memory'], default='memory')
    a = p.parse_args()
    try:
        book = Notebook.load(a.notebook)
        initial_messages(a.question, MemoryTool(book), a.mode)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    from tool_learning_runtime import ToolExtractor
    engine = ToolExtractor('baseline', max_swap_growth_mib=2560)
    result = run_memory(a.question, book, engine, a.mode)
    print(json.dumps(dict(result=result, model=engine.identity,
                          tokens=engine.tokens, max_swap_growth_mib=engine.max_swap_growth_mib,
                          memory=engine.memory[-1]), indent=2))
    if result['status'] not in ('completed', 'clarification'):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
