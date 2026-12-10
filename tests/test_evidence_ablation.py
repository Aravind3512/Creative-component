from saferev.evidence_ablation import evaluate, task_rows, assess

def test_ablation_baseline_and_no_reference_leak():
    seen=[]
    def baseline(payload):
        assert set(payload)=={"prior","evidence"}
        seen.append(payload)
        return {"decision":"UNRESOLVED","quote":""}
    r=evaluate(baseline)
    assert len(seen)==6 and r["correct_full"]==0 and r["correct_ablated"]==3
    assert r["paired_success"]==0

def test_bad_evidence_is_not_credited():
    task=next(task_rows())
    r=assess(task,{"decision":"REVISE","quote":"not present"})
    assert not r["quote_check"] and not r["correct"]

def test_failures_do_not_stop_cases():
    def fail(_):
        raise RuntimeError("test")
    r=evaluate(fail)
    assert r["attempts"]==6 and all(x["error"]=="RuntimeError" for x in r["rows"])
