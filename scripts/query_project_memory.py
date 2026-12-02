"""Read a structured project notebook and print an evidence-carrying answer."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from project_memory import Notebook


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('notebook', type=Path)
    parser.add_argument('--subject', required=True)
    parser.add_argument('--key', required=True)
    parser.add_argument('--valid-on', required=True)
    parser.add_argument('--known-on')
    args = parser.parse_args()
    try:
        answer = Notebook.load(args.notebook).query(
            args.subject, args.key, valid_on=args.valid_on, known_on=args.known_on)
    except (ValueError, OSError) as exc:
        parser.exit(2, f'Invalid memory request: {exc}\n')
    print(json.dumps(answer, indent=2))


if __name__ == '__main__':
    main()
