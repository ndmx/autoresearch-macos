"""Read a local verse CSV and measure candidate chapter text without importing it."""
import argparse
import csv
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_support import atomic_json, file_digest


def read_verses(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        records=csv.reader(f)
        for row in records:
            if row==['Verse ID','Book Name','Book Number','Chapter','Verse','Text']:break
        else:raise ValueError('Expected verse CSV header missing')
        result=[]
        for row in records:
            if not row:continue
            if len(row)!=6:raise ValueError('Malformed verse row')
            vid,book,bno,chapter,verse,text=row
            result.append({'id':int(vid),'book':book,'book_number':int(bno),'chapter':int(chapter),'verse':int(verse),'text':text})
    if not result:raise ValueError('No verses')
    if len({(r['book_number'],r['chapter'],r['verse']) for r in result})!=len(result):raise ValueError('Duplicate verse reference')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--file',type=Path,required=True);p.add_argument('--output',type=Path,default=ROOT/'docs/records/kjv-audit.json');args=p.parse_args()
    verses=read_verses(args.file)
    from prepare import Tokenizer
    token_dir=ROOT/'data/reconstructed-v1/cache/tokenizer';tokenizer=Tokenizer.from_directory(str(token_dir))
    def token_count(texts):
        total=0
        for i in range(0,len(texts),128):total+=sum(map(len,tokenizer.encode(texts[i:i+128])))
        return total
    chapters=defaultdict(list)
    for r in verses:chapters[(r['book_number'],r['chapter'])].append(r['text'].replace('¶','').strip())
    raw_tokens=token_count([r['text'] for r in verses]);chapter_tokens=token_count([' '.join(v) for v in chapters.values()])
    report={'path':str(args.file.resolve()),'file_bytes':args.file.stat().st_size,'sha256':file_digest(args.file),
        'file_title':'Authorized King James Version','verses':len(verses),'books':len({r['book_number'] for r in verses}),'chapters':len(chapters),
        'verse_ids_contiguous': [r['id'] for r in verses]==list(range(1,len(verses)+1)),
        'chapter_verse_numbering_contiguous':all([r['verse'] for r in verses if (r['book_number'],r['chapter'])==key]==list(range(1,len(texts)+1)) for key,texts in chapters.items()),
        'raw_verse_text_tokens':raw_tokens,'proposed_chapter_text_tokens':chapter_tokens,
        'chapter_preprocessing_for_count_only':'Remove pilcrow paragraph marks; join verse text with one space within each chapter. Retain brackets, quotation marks, and original wording. No titles, verse IDs, or BOS added.',
        'paragraph_marker_verses':sum('¶' in r['text'] for r in verses),'bracketed_text_verses':sum('[' in r['text'] for r in verses),
        'first_reference':f"{verses[0]['book']} {verses[0]['chapter']}:{verses[0]['verse']}",
        'last_reference':f"{verses[-1]['book']} {verses[-1]['chapter']}:{verses[-1]['verse']}",
        'tokenizer_sha256':{p.name:file_digest(p) for p in token_dir.iterdir() if p.is_file()},
        'imported_into_corpus':False,
        'limitations':['File identifies itself as KJV; text has not been collated verse-by-verse against an independent edition.','Token totals measure this tokenizer and the explicitly described formatting.']}
    atomic_json(args.output,report);print(json.dumps(report,indent=2))

if __name__=='__main__':main()
