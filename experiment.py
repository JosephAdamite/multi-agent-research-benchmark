from model import cli
import random

def run(model,n):
    rng=random.Random(42); rows=[]
    for i in range(n):
        a,b,c,d=[rng.randrange(1,100) for _ in range(4)]; expected=str(a+b+c+d)
        question=f'Source A: {a} and {b} units. Source B: {c} and {d} units. What is the sum of all units?'
        for condition in ('single','single_review','specialists'):
            before=model.calls; tokens_before=model.input_tokens+model.output_tokens; time_before=model.seconds
            if condition=='single': answer=model.ask('Return only the integer answer.',question,expected)
            elif condition=='single_review':
                draft=model.ask('Return only the integer answer.',question,expected)
                review=model.ask('Independently check the calculation and return only the integer.',question,expected)
                answer=model.ask('Resolve the two answers using the source data. Return only the integer.',f'{question}\nDraft: {draft}\nReview: {review}',expected)
            else:
                left=model.ask('Return only the sum of the two values.',f'{a} and {b}',str(a+b))
                right=model.ask('Return only the sum of the two values.',f'{c} and {d}',str(c+d))
                answer=model.ask('Combine the two subtotal reports. Return only the integer.',f'Subtotal A: {left}\nSubtotal B: {right}',expected)
            rows.append(dict(case=i,condition=condition,answer=answer,expected=expected,correct=answer==expected,calls=model.calls-before,tokens=(model.input_tokens+model.output_tokens-tokens_before) if model.backend!='mock' else None,seconds=model.seconds-time_before))
    metrics={}
    for c in ('single','single_review','specialists'):
        group=[x for x in rows if x['condition']==c]; metrics[c]={'accuracy':sum(x['correct'] for x in group)/n,'calls_per_case':sum(x['calls'] for x in group)/n,'mean_seconds':sum(x['seconds'] for x in group)/n,'mean_tokens':sum(x['tokens'] for x in group)/n if model.backend!='mock' else None}
    return {'metrics':metrics,'trials':rows}
if __name__=='__main__': cli(run)
