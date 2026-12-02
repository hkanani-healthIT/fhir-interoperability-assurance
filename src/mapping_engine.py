"""Execute restricted JSON rules on a v0.3 Bundle scaffold; audit before release."""
import argparse
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
from src.bundle_parser import convert_bundle, narrative
from src.semantic_audit import audit_bundle

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES = ROOT / 'mappings/v04_rules.json'
TARGETS = {
    'Patient.identifier.0.value', 'Patient.identifier.0.system',
    'Patient.identifier.0.type.coding.0.code', 'Patient.name.0.family',
    'Patient.name.0.given.0', 'Patient.birthDate', 'Patient.gender',
    'Encounter.identifier.0.value', 'Encounter.identifier.0.system',
    'Encounter.identifier.0.type.coding.0.code', 'Encounter.class.code',
    'Encounter.status', 'Ward.name', 'Room.name', 'Bed.name'
}
SOURCES = {'PID-3.1','PID-3.4','PID-3.5','PID-5.1','PID-5.2','PID-7','PID-8',
           'PV1-2','PV1-3.1','PV1-3.2','PV1-3.3','PV1-19.1','PV1-19.4','PV1-19.5'}


def strict_json(data):
    def unique(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f'Duplicate JSON key: {k}')
            obj[k] = v
        return obj
    return json.loads(data, object_pairs_hook=unique)


def validate_rules(config):
    if (not isinstance(config, dict) or set(config) != {'schema_version','profile','rules'}
        or type(config['schema_version']) is not int or config['schema_version'] != 1
        or config['profile'] != 'fimas-adt-a01-demo' or not isinstance(config['rules'], list)):
        raise ValueError('Unsupported mapping configuration schema/profile')
    targets, ids = set(), set()
    for r in config['rules']:
        if not isinstance(r, dict) or not all(isinstance(r.get(k), str) and r[k]
            for k in ('id','source','target','operation')):
            raise ValueError('Malformed mapping rule')
        op = r['operation']
        if op not in {'copy','lookup','date'}:
            raise ValueError('Unsupported operation')
        expected = {'id','source','target','operation'} | ({'table'} if op == 'lookup' else set())
        if set(r) != expected or r['target'] not in TARGETS or r['source'] not in SOURCES:
            raise ValueError('Unexpected rule property or unsupported source/target')
        if r['target'] in targets or r['id'] in ids:
            raise ValueError('Duplicate target or rule ID')
        if op == 'lookup' and (not isinstance(r['table'], dict) or not r['table'] or
            not all(isinstance(k,str) and k and isinstance(v,str) and v for k,v in r['table'].items())):
            raise ValueError('Invalid lookup table')
        targets.add(r['target']); ids.add(r['id'])
    if targets != TARGETS:
        raise ValueError('Missing required mapping target')


def source_value(source, key):
    segment, coord = key.split('-')
    positions = coord.split('.')
    line = next(x for x in source.splitlines() if x.startswith(segment+'|'))
    value = line.split('|')[int(positions[0])]
    return value.split('^')[int(positions[1])-1] if len(positions)==2 else value


def execute_rules(source, bundle, config):
    validate_rules(config)
    candidate = deepcopy(bundle)
    # v0.3 scaffold has deterministic resource order; preserve its references.
    roles = dict(zip(('Patient','Encounter','Ward','Room','Bed'),
                     (x['resource'] for x in candidate['entry'])))
    trace = []
    for rule in config['rules']:
        raw = source_value(source, rule['source'])
        op = rule['operation']
        if op == 'lookup':
            if raw not in rule['table']:
                raise ValueError(f"{rule['id']}: No lookup for source value")
            value = rule['table'][raw]
        elif op == 'date':
            if len(raw) != 8 or not raw.isdigit():
                raise ValueError(f"{rule['id']}: Expected YYYYMMDD")
            value = datetime.strptime(raw,'%Y%m%d').date().isoformat()
        else:
            value = raw
        role, *path = rule['target'].split('.')
        target = roles[role]
        keys = [int(k) if k.isdigit() else k for k in path]
        for k in keys[:-1]:
            target = target[k]
        target[keys[-1]] = value
        trace.append({'rule_id':rule['id'],'source_field':rule['source'],'source_value':raw,
                      'target':rule['target'],'target_value':value,'operation':op})
    # Refresh narratives from the candidate, not from stale v0.3 output.
    p,e,w,r,b = (roles[k] for k in ('Patient','Encounter','Ward','Room','Bed'))
    mrn=p['identifier'][0]; name=p['name'][0]
    p['text']=narrative(f"Patient: {name['given'][0]} {name['family']}",f"Medical record number: {mrn['value']}",
                        f"Identifier system: {mrn['system']}",f"Date of birth: {p['birthDate']}",f"Administrative gender: {p['gender']}")
    e['text']=narrative(f"Visit: {e['identifier'][0]['value']}", 'Class: inpatient encounter',f"Status: {e['status']}",
                        f"Location: {w['name']} / {r['name']} / {b['name']}",f"Patient MRN: {mrn['value']}")
    w['text']=narrative(f"Ward: {w['name']}")
    r['text']=narrative(f"Room: {r['name']}",f"Part of: {w['name']}")
    b['text']=narrative(f"Bed: {b['name']}",f"Part of: {r['name']}")
    return candidate, trace


def convert_configured(source, config):
    prior=convert_bundle(source)
    result={'status':'rejected','bundle':None,'rule_trace':[], 'field_accounting':[],
            'semantic_audit':{'status':'not_checked','checks':[],'issues':[]},
            'issues':prior['issues'],'fhir_conformance':'not_checked'}
    if prior['status']!='partial':
        return result
    try:
        candidate, trace=execute_rules(source,prior['bundle'],config)
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        result['issues']=[{'location':'rules','message':str(exc)}]
        return result
    audit=audit_bundle(source,candidate)
    # A failed candidate is never published as the output Bundle.
    # Trace describes the attempted rules, including any failed semantics.
    result.update(rule_trace=trace,semantic_audit=audit,issues=audit['issues'])
    if audit['status']=='passed':
        result.update(status='partial',bundle=candidate,
                      field_accounting=prior['field_accounting'],
                      message_metadata=prior['message_metadata'],event=prior['event'],visit=prior['visit'],
                      limitations=prior['limitations'])
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'datasets/hl7v2/adt_001.hl7')
    parser.add_argument('--rules',type=Path,default=DEFAULT_RULES)
    parser.add_argument('--candidate',type=Path,help='Audit existing Bundle rather than transform; rules ignored')
    parser.add_argument('--out-dir',type=Path,default=ROOT/'reports/v04')
    args=parser.parse_args()
    output=args.out_dir/'configured_bundle.json'
    report=args.out_dir/('candidate_audit.json' if args.candidate else 'configured_assurance.json')
    inputs=[args.source,args.candidate or args.rules]
    writes=[report] if args.candidate else [output,report]
    if any(p.resolve()==q.resolve() for p in inputs for q in writes):
        parser.exit(2,'Input must not be an output file\n')
    args.out_dir.mkdir(parents=True,exist_ok=True)
    try:
        raw=args.source.read_bytes(); source=raw.decode('utf-8')
        other=(args.candidate or args.rules).read_bytes()
        data=strict_json(other.decode('utf-8'))
        if args.candidate:
            result=audit_bundle(source,data)
            result['candidate_sha256']=hashlib.sha256(other).hexdigest()
            code=0 if result['status']=='passed' else 1
        else:
            result=convert_configured(source,data)
            result['rules_sha256']=hashlib.sha256(other).hexdigest()
            code=0 if result['status']=='partial' else 1
        result['source_sha256']=hashlib.sha256(raw).hexdigest()
    except (OSError,UnicodeError,ValueError) as exc:
        result={'status':'rejected','issues':[{'location':'input/config','message':str(exc)}],
                'bundle':None,'rule_trace':[],'semantic_audit':{'status':'not_checked','checks':[]}}
        code=2
    if not args.candidate:
        if result.get('bundle') is None:
            output.unlink(missing_ok=True)
        else:
            payload=(json.dumps(result['bundle'],indent=2)+'\n').encode('utf-8')
            output.write_bytes(payload)
            result['bundle_sha256']=hashlib.sha256(payload).hexdigest()
    report.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    audit=result if args.candidate else result['semantic_audit']
    print('Status:',result['status'])
    if not args.candidate: print('Rules executed:',len(result['rule_trace']))
    print('Semantic audit:',audit['status'] if not args.candidate else result['status'])
    print('Checks:',len(audit['checks']))
    print('Issues:',len(result['issues']))
    print('Report:',report.name)
    for issue in result['issues']: print(issue['location']+': '+issue['message'])
    return code

if __name__=='__main__':
    raise SystemExit(main())
