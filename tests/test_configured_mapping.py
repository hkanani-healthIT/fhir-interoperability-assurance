import json
from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import pytest
from src.bundle_parser import convert_bundle
from src.mapping_engine import convert_configured, strict_json, validate_rules
from src.semantic_audit import audit_bundle

ROOT=Path(__file__).resolve().parent.parent
SOURCE=(ROOT/'datasets/hl7v2/adt_001.hl7').read_bytes().decode()
SECOND=(ROOT/'datasets/hl7v2/adt_003.hl7').read_bytes().decode()
RULES=json.loads((ROOT/'mappings/v04_rules.json').read_text())
WRONG=json.loads((ROOT/'mappings/v04_rules_wrong_gender.json').read_text())

@pytest.mark.parametrize('source',[SOURCE,SECOND])
def test_unchanged_output(source):
    r=convert_configured(source,RULES)
    assert r['status']=='partial'
    assert r['bundle']==convert_bundle(source)['bundle']
    assert len(r['rule_trace'])==15
    assert len(r['semantic_audit']['checks'])==31
    assert r['semantic_audit']['status']=='passed'
    assert r['fhir_conformance']=='not_checked'
    assert sum(x['status']=='deferred_fhir_mapping' for x in r['field_accounting'])==2

@pytest.mark.parametrize('gender',['M','F','O','U'])
def test_gender_table(gender):
    s=SOURCE.replace('19800515|M','19800515|'+gender)
    assert convert_configured(s,RULES)['status']=='partial'

def test_bad_config_executes_but_audit_blocks():
    r=convert_configured(SOURCE,WRONG)
    assert r['status']=='rejected' and r['bundle'] is None
    assert len(r['rule_trace'])==15
    assert next(x for x in r['rule_trace'] if x['rule_id']=='P07')['target_value']=='female'
    assert r['semantic_audit']['status']=='failed'
    assert len(r['issues'])==2

@pytest.mark.parametrize('kind',['missing','duplicate_target','duplicate_id','bad_source','bad_target','bad_op','bad_table','bad_schema','extra_property','missing_lookup','bad_date'])
def test_bad_rules(kind):
    c=deepcopy(RULES); r=c['rules']; p=r[0]
    if kind=='missing': r.pop()
    elif kind=='duplicate_target': r[1]['target']=p['target']
    elif kind=='duplicate_id': r[1]['id']=p['id']
    elif kind=='bad_source': p['source']='MSH-99'
    elif kind=='bad_target': p['target']='Patient.resourceType'
    elif kind=='bad_op': p['operation']='eval'
    elif kind=='bad_table': r[1]['table']={'DEMO':4}
    elif kind=='bad_schema': c['schema_version']=2
    elif kind=='extra_property': p['extra']=True
    elif kind=='missing_lookup': r[1]['table']={'OTHER':'some-value'}
    elif kind=='bad_date': p['operation']='date'
    result=convert_configured(SOURCE,c)
    assert result['status']=='rejected' and result['bundle'] is None
    assert result['issues'][0]['location']=='rules'

def test_duplicate_json_key():
    with pytest.raises(ValueError,match='Duplicate JSON key'):
        strict_json('{"a": 1, "a": 2}')

@pytest.mark.parametrize('mutation', ['gender','birth','mrn','namespace','visit','class','status','bed','reference','narrative','period','coding_system','extra_identifier','missing_patient','malformed'])
def test_independent_candidate_mutations(mutation):
    b=deepcopy(convert_bundle(SOURCE)['bundle'])
    p,e,w,r,bed=[x['resource'] for x in b['entry']]
    if mutation=='gender': p['gender']='female'
    elif mutation=='birth': p['birthDate']='1980-05-16'
    elif mutation=='mrn': p['identifier'][0]['value']='99999'
    elif mutation=='namespace': p['identifier'][0]['system']='https://example.org/wrong'
    elif mutation=='visit': e['identifier'][0]['value']='OTHER'
    elif mutation=='class': e['class']['code']='AMB'
    elif mutation=='status': e['status']='finished'
    elif mutation=='bed': bed['name']='BED99'
    elif mutation=='reference': e['subject']['reference']='urn:uuid:00000000-0000-0000-0000-000000000000'
    elif mutation=='narrative': p['text']['div']=p['text']['div'].replace('JOHN','JANE')
    elif mutation=='period': e['period']={'start':'2026-12-01'}
    elif mutation=='coding_system': w['physicalType']['coding'][0]['system']='https://example.org/wrong'
    elif mutation=='extra_identifier': p['identifier'].append(deepcopy(p['identifier'][0]))
    elif mutation=='missing_patient': b['entry'].pop(0)
    elif mutation=='malformed': b=None
    result=audit_bundle(SOURCE,b)
    assert result['status']=='failed' and result['issues']

def test_unsupported_source():
    bad=SOURCE.replace('2.5.1','2.3')
    assert convert_configured(bad,RULES)['status']=='rejected'
    assert audit_bundle(bad,convert_bundle(SOURCE)['bundle'])['status']=='not_checked'

def test_cli_output_safety_and_candidate(tmp_path):
    cmd=[sys.executable,'-m','src.mapping_engine']
    def run(*args):
        return subprocess.run(cmd+list(map(str,args)),cwd=ROOT,capture_output=True,text=True)
    assert run('--out-dir',tmp_path).returncode==0
    bundle=tmp_path/'configured_bundle.json'
    report=tmp_path/'configured_assurance.json'
    assert bundle.exists()
    import hashlib
    assert json.loads(report.read_text())['bundle_sha256']==hashlib.sha256(bundle.read_bytes()).hexdigest()
    original=bundle.read_bytes()
    assert run('--candidate',bundle,'--out-dir',tmp_path).returncode==0
    assert bundle.read_bytes()==original
    assert run('--rules',ROOT/'mappings/v04_rules_wrong_gender.json','--out-dir',tmp_path).returncode==1
    assert not bundle.exists()
    assert json.loads(report.read_text())['status']=='rejected'
