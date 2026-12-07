import json
import random
from model import cli

CONDITIONS = ('single', 'single_review', 'specialists')

def make_case(i, rng):
    a,b = rng.sample(range(10,90),2)
    limit = rng.randrange(30,150)
    approved = bool(i % 3)
    docs = {'A': f'North team delivered {a} units. Approval: {"yes" if approved else "no"}.',
            'B': f'South team delivered {b} units. Combined delivery target: {limit} units.'}
    kind = ('lookup','aggregate','compare','eligibility')[i % 4]
    if kind=='lookup':
        question='How many units did North deliver?'
        answer,citations=str(a),['A']
    elif kind=='aggregate':
        question='How many units did the two teams deliver in total?'
        answer,citations=str(a+b),['A','B']
    elif kind=='compare':
        question='Which team delivered more units? Answer North or South.'
        answer,citations='North' if a>b else 'South',['A','B']
    else:
        question='Is the combined delivery target met AND North approved? Answer yes or no.'
        answer,citations='yes' if a+b>=limit and approved else 'no',['A','B']
    return kind,docs,question,dict(answer=answer,citations=citations)

def score(raw, expected):
    try:
        parsed=json.loads(raw)
        if not isinstance(parsed,dict) or not isinstance(parsed.get('answer'),str) or not isinstance(parsed.get('citations'),list):
            raise ValueError
        if not all(isinstance(x,str) for x in parsed['citations']):
            raise ValueError
        answer_ok=parsed['answer'].strip().casefold()==expected['answer'].casefold()
        citations_ok=set(parsed['citations'])==set(expected['citations'])
    except (ValueError,TypeError):
        answer_ok=citations_ok=False
    return dict(answer_correct=answer_ok,citations_correct=citations_ok,correct=answer_ok and citations_ok)

def run(model,n):
    rng=random.Random(42)
    rows=[]
    system='Answer only with JSON containing answer (string) and citations (list of supporting source IDs). Use only the supplied documents.'
    for i in range(n):
        kind,docs,question,expected=make_case(i,rng)
        prompt=f'Documents: {json.dumps(docs)}\nQuestion: {question}'
        fixture=json.dumps(expected)
        order=list(CONDITIONS)
        rng.shuffle(order)
        for condition in order:
            before=model.calls
            tokens_before=(model.input_tokens,model.output_tokens)
            time_before=model.seconds
            if condition=='single':
                raw=model.ask(system,prompt,fixture)
            elif condition=='single_review':
                draft=model.ask(system,prompt,fixture)
                review=model.ask(system+' Independently solve the question.',prompt,fixture)
                raw=model.ask(system+' Reconcile the proposed answers using source evidence.',prompt+f'\nDraft: {draft}\nReview: {review}',fixture)
            else:
                reports=[]
                for source in ('A','B'):
                    reports.append(model.ask('Extract relevant evidence from your assigned document. Do not invent facts.',
                                            f'Question: {question}\nDocument {source}: {docs[source]}',docs[source]))
                raw=model.ask(system+' Synthesize worker reports and verify against the documents.',prompt+'\nReports: '+json.dumps(reports),fixture)
            live=model.backend!='mock'
            rows.append(dict(case=i,kind=kind,condition=condition,answer=raw,expected=expected,
                             calls=model.calls-before,input_tokens=model.input_tokens-tokens_before[0] if live else None,
                             output_tokens=model.output_tokens-tokens_before[1] if live else None,
                             seconds=model.seconds-time_before,**score(raw,expected)))
    metrics={}
    for condition in CONDITIONS:
        group=[r for r in rows if r['condition']==condition]
        mean=lambda k: sum(r[k] for r in group)/len(group)
        by_kind={}
        for kind in sorted({r['kind'] for r in group}):
            subset=[r for r in group if r['kind']==kind]
            by_kind[kind]={'n':len(subset),'joint_accuracy':sum(r['correct'] for r in subset)/len(subset)}
        metrics[condition]=dict(answer_accuracy=mean('answer_correct'),citation_accuracy=mean('citations_correct'),
                                joint_accuracy=mean('correct'),calls_per_case=mean('calls'),
                                mean_seconds=mean('seconds'),
                                mean_input_tokens=mean('input_tokens') if model.backend!='mock' else None,
                                mean_output_tokens=mean('output_tokens') if model.backend!='mock' else None,
                                by_kind=by_kind)
    return {'metrics':metrics,'trials':rows}

if __name__=='__main__':
    cli(run)
