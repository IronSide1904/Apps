def analyze_operating_leverage(historicals, peers=None):
    op=float(historicals.get('EBIT',[0]).iloc[-1] or 0); rev=float(historicals.get('Revenue',[1]).iloc[-1] or 1); margin=op/rev
    label='Premium leverage' if margin>0.25 else 'Average leverage' if margin>0.1 else 'Weak leverage' if margin>=0 else 'Negative but improving'
    return {'classification':label,'metrics':{'operating_margin':margin,'opex_ratio':float(historicals.get('OPEX',[0]).iloc[-1] or 0)/rev},'summary':f'Operating margin is {margin:.1%}.','model_implications':['Higher durable margins can support higher terminal NOPAT margin.']}
