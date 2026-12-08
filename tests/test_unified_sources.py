import json
import httpx
import pytest
from google.transit import gtfs_realtime_pb2 as gtfs
from saferev.public_sources import ENDPOINTS, fetch_current

CAP = """<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><identifier>id1</identifier><sender>test@example.invalid</sender><sent>2026-01-01T00:00:00Z</sent><status>Actual</status><msgType>Alert</msgType><scope>Public</scope><info><event>Test weather record</event><headline>Test headline</headline><area><areaDesc>Iowa</areaDesc><geocode><valueName>UGC</valueName><value>IAC001</value></geocode></area></info></alert>"""
CHILD = "https://api.weather.gov/alerts/id1"

def run_feed(family, payload, state="", child=CAP):
    requests = []
    def respond(request):
        requests.append(request)
        if str(request.url) == CHILD:
            return httpx.Response(200, content=child.encode())
        assert str(request.url).startswith(ENDPOINTS[family])
        return httpx.Response(200, content=payload)
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        result = fetch_current(family, state, client=client)
    return result, requests

def test_nws():
    r, req = run_feed("NWS", json.dumps({"features":[{"id":CHILD}]}).encode(), "IA")
    assert r["status"] == "SUCCESS", r
    assert req[0].url.params["area"] == "IA"
    assert r["records"][0]["regions"] == ["IA"] and len(req) == 2

def test_fema_partial():
    r, _ = run_feed("IPAWS",json.dumps({"IpawsArchivedAlerts":[{"originalmessage":CAP},{}]}).encode(),"IA")
    assert r["status"] == "PARTIAL", r
    assert r["records"][0]["archived"] and not r["records"][0]["description"]

@pytest.mark.parametrize("cap",[CAP.replace(">Public<",">Private<"),CAP.replace(">Actual<",">Test<")])
def test_nonpublic_hidden(cap):
    r,_ = run_feed("IPAWS",json.dumps({"IpawsArchivedAlerts":[{"originalMessage":cap}]}).encode())
    assert r["records"] == []

def test_wzdx():
    p={"features":[{"id":"road1","properties":{"core_details":{"road_names":["I-35"],"direction":"northbound","update_date":"2026-01-01T00:00:00Z","event_type":"work-zone"},"vehicle_impact":"all-lanes-open","event_status":"active"}}]}
    r,_=run_feed("WZDX",json.dumps(p).encode(),"IA")
    assert r["status"]=="SUCCESS",r
    assert r["records"][0]["fields"]["vehicle_impact"]=="all-lanes-open"

def test_gtfs():
    feed=gtfs.FeedMessage()
    feed.header.gtfs_realtime_version="2.0"
    feed.header.timestamp=1767225600
    e=feed.entity.add(id="alert1")
    e.alert.header_text.translation.add(text="Service delay",language="en")
    e.alert.effect=gtfs.Alert.SIGNIFICANT_DELAYS
    r,_=run_feed("GTFS",feed.SerializeToString(),"MA")
    assert r["status"]=="SUCCESS",r
    assert r["records"][0]["headline"]=="Service delay"

@pytest.mark.parametrize("family",["GTFS","WZDX"])
def test_outside(family):
    r,req=run_feed(family,b"","CA")
    assert r["status"]=="OUTSIDE_COVERAGE" and not req

def test_malformed():
    r,_=run_feed("WZDX",b"invalid")
    assert r["status"]=="ERROR"

def test_untrusted_child():
    r,req=run_feed("NWS",json.dumps({"features":[{"id":"https://evil.invalid/alerts/id"}]}).encode())
    assert len(req)==1 and r["status"]=="PARTIAL" and not r["records"]

def test_invalid():
    with pytest.raises(ValueError):
        fetch_current("OTHER")
    with pytest.raises(ValueError):
        fetch_current("NWS","XX")

def test_http_error():
    with httpx.Client(transport=httpx.MockTransport(lambda _:httpx.Response(503))) as c:
        r=fetch_current("NWS",client=c)
    assert r["status"]=="ERROR" and "503" in r["notes"][0]


def test_broad_weather_index_no_child_requests():
    features=[{"id":"https://api.weather.gov/alerts/id"+str(i),"properties":{"id":"id"+str(i),"sender":"agency@example.invalid","status":"Actual","messageType":"Alert","event":"Test","sent":"2026-01-01T00:00:00Z","expires":"2026-01-02T00:00:00Z","geocode":{"UGC":["IAC001"]}}} for i in range(30)]
    calls=[]
    def response(req):
        calls.append(req)
        return httpx.Response(200,json={"features":features})
    with httpx.Client(transport=httpx.MockTransport(response)) as client:
        r=fetch_current("NWS",client=client,limit=1000,broad=True)
    assert len(calls)==1 and r["inspected"]==30 and len(r["records"])==30, r
    assert not r["truncated"]
    assert r["records"][0]["representation"]=="NWS_JSON_INDEX"
    assert len({x["sha256"] for x in r["records"]})==30
