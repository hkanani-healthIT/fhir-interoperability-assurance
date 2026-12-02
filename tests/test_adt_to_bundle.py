import json
from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import pytest
from src.bundle_parser import convert_bundle, check_references
from src.adt_parser import convert_adt

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'datasets/hl7v2'
SOURCE = (DATA / 'adt_001.hl7').read_bytes().decode('ascii')
SECOND = (DATA / 'adt_003.hl7').read_bytes().decode('ascii')
EXPECTED = json.loads((ROOT / 'examples/adt_bundle_expected_summary.json').read_text(encoding='utf-8'))


def resources(bundle):
    return [e['resource'] for e in bundle['entry']]


@pytest.mark.parametrize('name,source', [('adt_001', SOURCE), ('adt_003', SECOND)])
def test_expected_semantics(name, source):
    r = convert_bundle(source)
    p, e, w, ro, b = resources(r['bundle'])
    actual = {'patient_id': p['identifier'][0]['value'], 'family': p['name'][0]['family'],
              'given': p['name'][0]['given'][0], 'birthDate': p['birthDate'], 'gender': p['gender'],
              'visit_id': e['identifier'][0]['value'], 'class': e['class']['code'], 'status': e['status'],
              'ward': w['name'], 'room': ro['name'], 'bed': b['name']}
    assert actual == EXPECTED[name]
    assert r['status'] == 'partial' and r['issues'] == []
    assert p == convert_adt(source)['patient']
    assert r['fhir_conformance'] == 'not_checked'


def test_accounting():
    r = convert_bundle(SOURCE)
    rows = r['field_accounting']
    before = convert_adt(SOURCE)['field_accounting']
    assert {x['source_field']: x['source_value'] for x in rows} == {x['source_field']: x['source_value'] for x in before}
    assert len(rows) == len({x['source_field'] for x in rows}) == 25
    assert sum(x['status'] == 'mapped' for x in rows) == 10
    assert {x['source_field'] for x in rows if x['status'] == 'deferred_fhir_mapping'} == {'EVN-1', 'EVN-2'}
    assert all(x.get('target_elements') for x in rows if x['source_field'] in {'PV1-2','PV1-3','PV1-19'})


def test_relationships():
    r = convert_bundle(SOURCE)
    bundle = r['bundle']
    p, e, w, ro, b = bundle['entry']
    assert e['resource']['subject']['reference'] == p['fullUrl']
    assert e['resource']['location'][0]['location']['reference'] == b['fullUrl']
    assert b['resource']['partOf']['reference'] == ro['fullUrl']
    assert ro['resource']['partOf']['reference'] == w['fullUrl']
    assert r['reference_integrity'] == 'passed' and check_references(bundle) == []


def test_terminology_and_namespace():
    p, e, w, ro, b = resources(convert_bundle(SOURCE)['bundle'])
    assert e['class']['system'] == 'http://terminology.hl7.org/CodeSystem/v3-ActCode'
    assert e['identifier'][0]['system'] == 'https://example.org/demo/visit'
    assert e['identifier'][0]['system'] != p['identifier'][0]['system']
    assert e['identifier'][0]['type']['coding'][0]['code'] == 'VN'
    assert e['location'][0]['status'] == 'active'
    for resource, code in zip((w, ro, b), ('wa','ro','bd')):
        assert resource['physicalType']['coding'][0] == {'system':'http://terminology.hl7.org/CodeSystem/location-physical-type','code':code}


def test_no_invented_timestamps():
    r = convert_bundle(SOURCE)
    e = resources(r['bundle'])[1]
    assert 'period' not in e and 'timestamp' not in r['bundle']
    assert r['event'] == convert_adt(SOURCE)['event']


def test_deterministic_bundle_local_ids():
    first = convert_bundle(SOURCE)['bundle']
    assert first == convert_bundle(SOURCE)['bundle']
    assert {e['fullUrl'] for e in first['entry']}.isdisjoint({e['fullUrl'] for e in convert_bundle(SECOND)['bundle']['entry']})


@pytest.mark.parametrize('ending', ['\r','\n','\r\n'])
def test_delimiters(ending):
    assert convert_bundle(SOURCE.replace('\r',ending))['bundle'] == convert_bundle(SOURCE)['bundle']


@pytest.mark.parametrize('source,location', [
    ('', 'message'), (SOURCE.replace('|2.5.1','|2.3'),'MSH-12'),
    (SOURCE.replace('PV1|1|I','PV1|1|O'),'PV1-2'),
    (SOURCE.replace('VISIT001^^^DEMO^VN','VISIT001^^^OTHER^VN'),'PV1-19'),
    (SOURCE.replace('19800515','19800230'),'PID'),
    (SOURCE + 'ZCU|LOCAL\r','message'),
])
def test_rejection(source, location):
    r = convert_bundle(source)
    assert r['status'] == 'rejected' and r['bundle'] is None
    assert r['reference_integrity'] == 'not_checked'
    assert r['issues'][0]['location'] == location


@pytest.mark.parametrize('mutation,expected', [
    ('dangling','unresolved reference'), ('wrong_type','wrong target resource type'),
    ('duplicate','Duplicate fullUrl'), ('cycle','hierarchy'),
    ('wrong_bed','hierarchy'), ('missing_location','exactly one Encounter location'),
    ('wrong_bundle','collection Bundle'), ('bad_uuid','Invalid bundle-local fullUrl'),
    ('missing_entry','three Locations'), ('ward_parent','Ward must be root'),
])
def test_reference_mutations(mutation, expected):
    bundle = deepcopy(convert_bundle(SOURCE)['bundle'])
    p,e,w,ro,b = bundle['entry']
    if mutation == 'dangling': e['resource']['subject']['reference'] = 'urn:uuid:00000000-0000-0000-0000-000000000000'
    elif mutation == 'wrong_type': e['resource']['subject']['reference'] = w['fullUrl']
    elif mutation == 'duplicate': w['fullUrl'] = p['fullUrl']
    elif mutation == 'cycle': b['resource']['partOf']['reference'] = b['fullUrl']
    elif mutation == 'wrong_bed': e['resource']['location'][0]['location']['reference'] = ro['fullUrl']
    elif mutation == 'missing_location': e['resource']['location'] = []
    elif mutation == 'wrong_bundle': bundle['type'] = 'transaction'
    elif mutation == 'bad_uuid': p['fullUrl'] = 'not-a-uuid'
    elif mutation == 'missing_entry': bundle['entry'].pop()
    elif mutation == 'ward_parent': w['resource']['partOf'] = {'reference':b['fullUrl']}
    assert any(expected in issue for issue in check_references(bundle))


@pytest.mark.parametrize('bad,exit_code', [('adt_002_invalid_version.hl7',1),('nonexistent.hl7',2)])
def test_cli_removes_stale_bundle(tmp_path, bad, exit_code):
    cmd = [sys.executable, '-m', 'src.bundle_parser']
    good = subprocess.run(cmd + [str(DATA/'adt_001.hl7'),'--out-dir',str(tmp_path)],cwd=ROOT,capture_output=True,text=True)
    assert good.returncode == 0, good.stderr
    assert (tmp_path/'adt_bundle.json').exists()
    result = subprocess.run(cmd + [str(DATA/bad),'--out-dir',str(tmp_path)],cwd=ROOT,capture_output=True,text=True)
    assert result.returncode == exit_code
    assert not (tmp_path/'adt_bundle.json').exists()
    report = json.loads((tmp_path/'adt_bundle_assurance.json').read_text(encoding='utf-8'))
    assert report['status'] == 'rejected'
