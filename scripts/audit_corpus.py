"""Offline source-token accounting and exact replay of the current packing policy."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from huggingface_hub import hf_hub_download

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_support import atomic_json, file_digest
from scripts.rebuild_corpus import rows, render


def merged_length(intervals):
    total=0;end=-1
    for a,b in sorted(intervals):
        total+=max(0,b-max(a,end));end=max(end,b)
    return total


def pack_audit(fragments, batch_size, context, batches, compare=None, buffer_size=1000, refill_size=128):
    """Mirror prepare.make_dataloader; count target slots, not unused prefetch."""
    if not fragments:raise ValueError('No fragments')
    buffer=[];cursor=0;epoch=1
    counts=defaultdict(Counter);intervals=defaultdict(list)
    loaded=set();selected=set();cropped=Counter();epochs=Counter()
    digest=hashlib.sha256();row_count=batch_size*batches
    for batch in range(batches):
        actual_rows=[]
        for _ in range(batch_size):
            row=[];pos=0;capacity=context+1
            while pos<capacity:
                while len(buffer)<buffer_size:
                    stop=min(cursor+refill_size,len(fragments))
                    buffer.extend((i,epoch) for i in range(cursor,stop));loaded.update(range(cursor,stop))
                    cursor=stop
                    if cursor==len(fragments):cursor=0;epoch+=1
                remaining=capacity-pos;best=-1;best_len=0
                for i,(fid,_) in enumerate(buffer):
                    n=len(fragments[fid]['tokens'])
                    if n<=remaining and n>best_len:best=i;best_len=n
                if best<0:best=min(range(len(buffer)),key=lambda i:len(fragments[buffer[i][0]]['tokens']))
                fid,ep=buffer.pop(best);f=fragments[fid];tokens=f['tokens'];used=min(remaining,len(tokens))
                src=f['source'];selected.add(fid);epochs[ep]+=1;counts[src]['fragment_selections']+=1
                counts[src]['packed_positions_including_row_start']+=used
                # The first position in each row is an input-only BOS, not a target.
                start=1 if pos==0 else 0
                counts[src]['target_tokens']+=used-start
                counts[src]['target_bos_tokens']+=int(start==0 and used>0)
                if used>start:intervals[fid].append((start,used))
                if used<len(tokens):
                    counts[src]['crop_events']+=1;counts[src]['discarded_tail_tokens']+=len(tokens)-used;cropped[fid]+=1
                row.extend(tokens[:used]);pos+=used
            actual_rows.append(row)
        array=np.asarray(actual_rows,dtype=np.int64)
        digest.update(array.tobytes())
        if compare is not None:
            x,y,_=next(compare)
            assert np.array_equal(array[:,:-1],x.cpu().numpy()),f'Input mismatch at batch {batch}'
            assert np.array_equal(array[:,1:],y.cpu().numpy()),f'Target mismatch at batch {batch}'
    total_by_source=Counter();unique_by_source=Counter();doc_used=defaultdict(set)
    for fid,f in enumerate(fragments):
        total_by_source[f['source']]+=len(f['tokens'])-1
        unique=merged_length([(max(1,a),b) for a,b in intervals[fid] if b>max(1,a)])
        unique_by_source[f['source']]+=unique
        if unique:doc_used[f['source']].add(f['document'])
    for src,total in total_by_source.items():
        c=counts[src];c['unique_content_tokens_seen']=unique_by_source[src]
        c['repeated_content_target_tokens']=c['target_tokens']-c['target_bos_tokens']-unique_by_source[src]
        c['available_content_tokens']=total;c['content_coverage_percent']=100*unique_by_source[src]/total if total else 0
        c['source_documents_touched']=len(doc_used[src])
    targets=context*row_count
    assert sum(c['target_tokens'] for c in counts.values())==targets
    return {'batches':batches,'batch_size':batch_size,'context_tokens':context,'target_tokens':targets,
        'row_start_bos_excluded_from_targets':row_count,'row_stream_sha256':digest.hexdigest(),
        'verified_against_actual_loader':compare is not None,'source_counts':dict(counts),
        'unique_fragments_loaded':len(loaded),'unique_fragments_selected':len(selected),
        'unique_fragments_never_loaded':len(fragments)-len(loaded),'buffered_at_stop':len(buffer),
        'selected_fragments_by_epoch':dict(epochs),'unique_fragments_cropped':len(cropped)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,default=ROOT/'runs/experiment-20260923T235002Z-3c63ae')
    parser.add_argument('--output',type=Path,default=ROOT/'docs/records/corpus-audit.json')
    args=parser.parse_args();run=args.run.resolve();meta=json.loads((run/'run.json').read_text());cfg=json.loads((run/'experiment.json').read_text())
    corpus=Path(cfg['corpus']);manifest=json.loads((corpus/'manifest.json').read_text())
    assert file_digest(corpus/'manifest.json')==meta['corpus_manifest_sha256']
    for name,sha in meta['source_sha256'].items():assert file_digest(run/name)==sha
    for name,sha in meta['tokenizer_sha256'].items():assert file_digest(corpus/'cache/tokenizer'/name)==sha
    documents={};source_totals={}
    for source in manifest['sources']:
        path=hf_hub_download(repo_id=source['repo'],filename=source['file'],revision=source['revision'],repo_type='dataset',local_files_only=True)
        assert file_digest(path)==source['source_file_sha256']
        selected=unique=0
        for row in rows(path):
            text=render(row,source['fields'])
            if not text:continue
            key=hashlib.sha256(text.encode()).hexdigest();selected+=1
            if key not in documents:documents[key]={'text':text,'source':source['repo']};unique+=1
            if selected>=source['max_rows']:break
        assert selected==source['selected_rows'] and unique==source['unique_rows_added']
        source_totals[source['repo']]={'selected_rows':selected,'unique_documents':unique,'duplicates_removed':selected-unique}
        print('Recovered provenance:',source['repo'],unique,flush=True)
    sys.path.insert(0,str(run))
    import prepare
    tokenizer=prepare.Tokenizer.from_directory(str(corpus/'cache/tokenizer'))
    bos=tokenizer.get_bos_token_id();splits={};all_fragments={}
    for split in ('train','validation'):
        keys=json.loads((corpus/f'{split}.document-hashes.json').read_text())
        text='\n\n'.join(documents[k]['text'] for k in keys)+'\n'
        assert hashlib.sha256(text.encode()).hexdigest()==manifest['outputs'][split]['sha256']
        assert file_digest(corpus/f'{split}.txt')==manifest['outputs'][split]['sha256']
        del text
        totals=defaultdict(Counter);fragments=[]
        for offset in range(0,len(keys),128):
            chunk=keys[offset:offset+128];encoded=tokenizer.encode([documents[k]['text'] for k in chunk])
            texts=[];owners=[]
            for key,doc_tokens in zip(chunk,encoded):
                doc=documents[key];src=doc['source'];totals[src]['documents']+=1
                totals[src]['document_text_tokens']+=len(doc_tokens);totals[src]['utf8_bytes_without_join_separators']+=len(doc['text'].encode())
                parts=[part.strip() for part in doc['text'].split('\n\n') if part.strip()]
                totals[src]['loader_fragments']+=len(parts)
                totals[src]['documents_split_at_blank_lines']+=int(len(parts)>1)
                for part in parts:texts.append(part);owners.append((key,src))
            encoded_parts=tokenizer.encode(texts,prepend=bos)
            for (key,src),tokens in zip(owners,encoded_parts):
                totals[src]['loader_content_tokens']+=len(tokens)-1
                totals[src]['loader_bos_tokens']+=1
                totals[src]['fragments_longer_than_context_plus_one']+=int(len(tokens)>prepare.MAX_SEQ_LEN+1)
                fragments.append({'document':key,'source':src,'tokens':np.asarray(tokens,dtype=np.int32)})
        all_fragments[split]=fragments;splits[split]={'sources':dict(totals),'documents':len(keys),'loader_fragments':len(fragments),'loader_content_tokens':sum(t['loader_content_tokens'] for t in totals.values())}
        print('Tokenized',split,len(fragments),'loader fragments',flush=True)
    batch_size=cfg['train']['DEVICE_BATCH_SIZE'];context=prepare.MAX_SEQ_LEN
    accumulation=cfg['train']['TOTAL_BATCH_SIZE']//(batch_size*context)
    count=meta['metrics']['num_steps']*accumulation
    training=pack_audit(all_fragments['train'],batch_size,context,count,compare=prepare.make_dataloader(tokenizer,batch_size,context,'train'))
    assert training['target_tokens']==meta['metrics']['total_tokens']
    print('Verified actual training batches:',count,flush=True)
    validation=pack_audit(all_fragments['validation'],batch_size,context,cfg['evaluation_tokens']//(batch_size*context),compare=prepare.make_dataloader(tokenizer,batch_size,context,'val'))
    print('Verified actual validation batches',flush=True)
    report={'schema_version':1,'run':run.name,'corpus_manifest_sha256':meta['corpus_manifest_sha256'],
        'tokenizer_sha256':meta['tokenizer_sha256'],'source_provenance':source_totals,'splits':splits,
        'training_replay':training,'validation_replay':validation,
        'definitions':{'document_text_tokens':'Each rendered source record encoded intact, without added BOS or file separators.',
        'loader_content_tokens':'Actual blank-line fragments tokenized separately, excluding BOS.',
        'target_tokens':'Slots used by training loss, including internal BOS; excludes first BOS of each row.',
        'unique_content_tokens_seen':'Unique fragment token positions observed as targets, excluding BOS; identical text in distinct positions still counts separately.',
        'discarded_tail_tokens':'Tokens removed from selected fragment occurrences when cropping; excludes unselected buffered fragments.',
        'replay':'Exact deterministic stream for saved optimizer-step count, not a fresh timed training run; unused prefetched next batch excluded.'},
        'limitations':['Source categories overlap; counts attribute each exact-deduplicated record to its first source in the recipe.',
        'Token shares depend on this tokenizer and preprocessing.','Blank-line splitting can separate questions from answers and break code blocks.',
        'No corpus, tokenizer, source snapshot, or model checkpoint was modified.']}
    atomic_json(args.output,report);print('Saved',args.output,flush=True)

if __name__=='__main__':main()
