"""Rebuild a pinned, deliberately sampled corpus; never claim historical equality."""
import argparse
import hashlib
import json
from pathlib import Path

from huggingface_hub import hf_hub_download
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def rows(path):
    if path.endswith('.parquet'):
        for batch in pq.ParquetFile(path).iter_batches(batch_size=1024):
            yield from batch.to_pylist()
    else:
        with open(path, encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)

def render(row, fields):
    parts = []
    for field in fields:
        value = row[field]  # fail on schema drift instead of silently skipping a source
        if field == 'messages':
            value = '\n\n'.join(f"{m['role']}: {m['content']}" for m in value)
        if not isinstance(value, str):
            raise TypeError(f'Expected text in {field}')
        parts.append(value.strip())
    return '\n\n'.join(p for p in parts if p).replace('\r\n', '\n').strip()

def build(recipe_path, output):
    recipe = json.loads(recipe_path.read_text())
    if output.exists():
        raise FileExistsError(f'{output} already exists; choose a new output to preserve provenance.')
    output.mkdir(parents=True)
    documents = {}
    sources = []
    for source in recipe['sources']:
        path = hf_hub_download(repo_id=source['repo'], filename=source['file'],
                               revision=source['revision'], repo_type='dataset')
        count = unique = 0
        for row in rows(path):
            text = render(row, source['fields'])
            if not text:
                continue
            digest = hashlib.sha256(text.encode()).hexdigest()
            count += 1
            if digest not in documents:
                documents[digest] = text
                unique += 1
            if count >= source['max_rows']:
                break
        if not count:
            raise ValueError(f'No documents from {source["repo"]}')
        sources.append(source | {'source_file_sha256': sha(path), 'selected_rows': count, 'unique_rows_added': unique})
        print(source['repo'], count, 'selected rows', flush=True)
    ranked = sorted(documents, key=lambda key: hashlib.sha256((recipe['seed']+key).encode()).hexdigest())
    split = int(len(ranked)*0.95)
    if not 0 < split < len(ranked):
        raise ValueError('Not enough unique documents for both splits')
    output_meta = {}
    for name, keys in [('train',ranked[:split]), ('validation',ranked[split:])]:
        dest = output / f'{name}.txt'
        dest.write_text('\n\n'.join(documents[k] for k in keys)+'\n', encoding='utf-8')
        (output/f'{name}.document-hashes.json').write_text(json.dumps(keys)+'\n')
        output_meta[name] = {'file':dest.name,'documents':len(keys),'bytes':dest.stat().st_size,'sha256':sha(dest)}
    manifest = recipe | {'sources':sources, 'recipe_sha256':sha(recipe_path), 'outputs':output_meta}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(output_meta,indent=2))

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--recipe',type=Path,default=ROOT/'docs/records/corpus-recipe.json')
    parser.add_argument('--output',type=Path,default=ROOT/'data/reconstructed-v1')
    args=parser.parse_args()
    build(args.recipe,args.output)
