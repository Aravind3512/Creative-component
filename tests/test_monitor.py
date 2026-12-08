from datetime import UTC, datetime, timedelta
import json
import unittest
from saferev import monitor as m

T = datetime(2026, 12, 8, 12, tzinfo=UTC)

def record(family='WZDX', value='active', source_time=T):
    return dict(id='id1', identity_namespace='agency', headline='Road work', event='work zone', type='Road event', source_time=m.stamp(source_time), effective=m.stamp(T-timedelta(hours=1)), expires=m.stamp(T+timedelta(days=1)), regions=['IA'], area='Iowa', fields={'event_status': value}, sha256='a'*64)

def batch(family='WZDX', at=T, status='SUCCESS', records=None):
    return dict(family=family, checked_at=m.stamp(at), status=status, records=[record(family)] if records is None else records, inspected=1, rejected=0)

class Tests(unittest.TestCase):
    def test_dedupe(self):
        s=m.merge(m.empty(),[batch()],T)
        n=T+timedelta(minutes=30)
        s=m.merge(s,[batch(at=n)],n)
        self.assertEqual(len(s['versions']),1)
        self.assertEqual(s['versions'][0]['last_seen'],m.stamp(n))
    def test_change_and_compare(self):
        s=m.merge(m.empty(),[batch()],T)
        n=T+timedelta(minutes=30)
        s=m.merge(s,[batch(at=n,records=[record(value='planned')])],n)
        self.assertEqual(len(s['versions']),2)
        self.assertEqual(m.differences(s['versions'][1],s['versions'][0])[0]['Later'],'planned')
    def test_failure_retains(self):
        s=m.merge(m.empty(),[batch()],T)
        n=T+timedelta(minutes=30)
        s=m.merge(s,[batch(at=n,status='ERROR',records=[])],n)
        self.assertEqual(len(s['versions']),1)
        self.assertEqual(s['health']['WZDX']['last_success'],m.stamp(T))
        self.assertEqual(m.label(s['versions'][0],s,n),'Status unknown / stale')
    def test_empty_not_resolved(self):
        s=m.merge(m.empty(),[batch()],T)
        n=T+timedelta(minutes=30)
        s=m.merge(s,[batch(at=n,status='EMPTY_SAMPLE',records=[])],n)
        self.assertEqual(m.label(s['versions'][0],s,n),'Not seen in latest sample')
    def test_gtfs_clock(self):
        s=m.merge(m.empty(),[batch('GTFS')],T)
        n=T+timedelta(minutes=30)
        s=m.merge(s,[batch('GTFS',n,records=[record('GTFS',source_time=n)])],n)
        self.assertEqual(len(s['versions']),1)
    def test_archive(self):
        s=m.merge(m.empty(),[batch('IPAWS')],T)
        self.assertEqual(m.label(s['versions'][0],s,T),'Historical archive')
        self.assertIsNone(s['versions'][0]['record']['area'])
    def test_stale(self):
        s=m.merge(m.empty(),[batch()],T)
        self.assertEqual(m.label(s['versions'][0],s,T),'Source reports active')
        self.assertEqual(m.label(s['versions'][0],s,T+timedelta(hours=2)),'Status unknown / stale')
    def test_retention(self):
        s=m.merge(m.empty(),[batch()],T)
        s=m.merge(s,[],T+timedelta(days=15))
        self.assertEqual(s['versions'],[])
    def test_invalid_fingerprint(self):
        s=m.merge(m.empty(),[batch()],T)
        s['versions'][0]['record']['headline']='bad'
        with self.assertRaises(ValueError): m.read(json.dumps(s).encode())
    def test_out_of_order(self):
        s=m.merge(m.empty(),[batch()],T)
        with self.assertRaises(ValueError): m.merge(s,[],T-timedelta(minutes=1))

    def test_road_window_without_status(self):
        r=record()
        del r["fields"]["event_status"]
        s=m.merge(m.empty(),[batch(records=[r])],T)
        self.assertEqual(m.label(s["versions"][0],s,T),"Within declared source window")

    def test_weather_expiration_is_not_hazard_end(self):
        r=record("NWS")
        r["expires"]=m.stamp(T-timedelta(minutes=1))
        s=m.merge(m.empty(),[batch("NWS",records=[r])],T)
        self.assertEqual(m.label(s["versions"][0],s,T),"Message refresh due (not hazard end)")

    def test_gtfs_presence_and_carrier_freshness(self):
        s=m.merge(m.empty(),[batch("GTFS")],T)
        self.assertEqual(m.label(s["versions"][0],s,T),"Alert present (no declared display period)")
        self.assertEqual(m.label(s["versions"][0],s,T+timedelta(minutes=11)),"Status unknown / stale")

    def test_projection_rejection_is_explained(self):
        r=record()
        r["fields"]["road_names"]=["a"*4000]
        s=m.merge(m.empty(),[batch(records=[r])],T)
        self.assertEqual(s["health"]["WZDX"]["rejection_reasons"],{"projection_size_limit":1})
        self.assertEqual(s["health"]["WZDX"]["status"],"PARTIAL")

    def test_large_transit_scope_preserves_summary(self):
        r=record("GTFS")
        scope=[{"route_id":str(i),"stop_id":"a"*100} for i in range(80)]
        r["fields"]["informed_entity"]=scope
        s=m.merge(m.empty(),[batch("GTFS",records=[r])],T)
        self.assertEqual(s["health"]["GTFS"]["compacted"],1)
        self.assertEqual(s["health"]["GTFS"]["rejected"],0)
        self.assertEqual(s["health"]["GTFS"]["status"],"PARTIAL")
        f=s["versions"][0]["record"]["fields"]
        self.assertTrue(f["scope_compacted"])
        self.assertEqual(f["informed_entity_count"],80)
        self.assertEqual(f["informed_entity_sha256"],m.digest(scope))
        self.assertNotIn("informed_entity",f)
        self.assertLessEqual(len(f["informed_entity_preview"]),5)

    def test_explicit_cap_reference_links_without_merge(self):
        import hashlib
        prior=record("NWS")
        prior["identity_namespace"]=hashlib.sha256(b"sender").hexdigest()
        s=m.merge(m.empty(),[batch("NWS",records=[prior])],T)
        update=dict(prior,id="update",type="Update",source_time=m.stamp(T+timedelta(minutes=1)),
                    references=["sender,id1,"+m.stamp(T)])
        n=T+timedelta(minutes=2)
        s=m.merge(s,[batch("NWS",n,records=[update])],n)
        self.assertEqual(len(s["versions"]),2)
        self.assertEqual(len({v["entity"] for v in s["versions"]}),2)
        current=next(v for v in s["versions"] if v["record"]["id"]=="update")
        self.assertEqual([v["record"]["id"] for v in m.cap_predecessors(current,s)],["id1"])
        self.assertNotIn("sender,",json.dumps(s))

    def test_older_source_does_not_replace_newer(self):
        s=m.merge(m.empty(),[batch()],T)
        n=T+timedelta(minutes=30)
        s=m.merge(s,[batch(at=n,records=[record(value="planned",source_time=T-timedelta(minutes=1))])],n)
        self.assertEqual(len(s["versions"]),1)
        self.assertEqual(s["health"]["WZDX"]["out_of_order"],1)
        self.assertEqual(s["versions"][0]["record"]["fields"]["event_status"],"active")

    def test_nws_active_index_refresh_due(self):
        r=record("NWS")
        r["expires"]=m.stamp(T-timedelta(minutes=1))
        s=m.merge(m.empty(),[batch("NWS",records=[r])],T)
        v=s["versions"][0]
        self.assertEqual(m.label(v,s,T),"Message refresh due (not hazard end)")
        self.assertTrue(m.current_observation(v,s,T))
        self.assertFalse(m.current_observation(v,s,T+timedelta(hours=2)))

    def test_representation_migration_not_semantic_diff(self):
        s=m.merge(m.empty(),[batch("NWS")],T)
        before=s["versions"][0]
        after={**before,"record":{**before["record"],"representation":"NWS_JSON_INDEX"}}
        self.assertIn("Not comparable",m.differences(before,after)[0]["Observation"])

if __name__=='__main__': unittest.main()
