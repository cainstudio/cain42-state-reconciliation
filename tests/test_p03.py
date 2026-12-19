from reconcile.p03_rules import evaluate_reconciliation
def test_ok():
    s={"conflict_detection":True,"conflicts_expected":1,"show_conflicts":True,"owner_assignments":True,"tenant_boundary":True,"rollback_plan":True,"silent_overwrite":False,"authority_from_memory":False,"agents":[{"id":"a1","entries":[{"key":"status","value":"ok"}]},{"id":"a2","entries":[{"key":"status","value":"bad"}]}]}
    assert evaluate_reconciliation(s)['verdict']=='RECONCILABLE'
