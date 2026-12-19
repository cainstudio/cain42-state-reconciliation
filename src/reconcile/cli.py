from __future__ import annotations
import argparse,json
from .p03_rules import evaluate_reconciliation
def main(argv=None):
    p=argparse.ArgumentParser(prog='state-reconcile'); p.add_argument('sample'); a=p.parse_args(argv)
    r=evaluate_reconciliation(json.loads(open(a.sample).read())); print(json.dumps(r,indent=2)); return 0 if r['verdict']=='RECONCILABLE' else 2
if __name__=='__main__': raise SystemExit(main())
