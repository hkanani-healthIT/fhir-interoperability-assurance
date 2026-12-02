"""Synthetic ADT A01 to FHIR R4 collection Bundle; not a clinical integration engine."""
import argparse
from copy import deepcopy
from html import escape
import json
from pathlib import Path
from uuid import UUID, uuid5, NAMESPACE_URL

from src.adt_parser import convert_adt

ROOT = Path(__file__).resolve().parent.parent
VISIT_SYSTEM = 'https://example.org/demo/visit'
ACT_SYSTEM = 'http://terminology.hl7.org/CodeSystem/v3-ActCode'
TYPE_SYSTEM = 'http://terminology.hl7.org/CodeSystem/v2-0203'
LOCATION_SYSTEM = 'http://terminology.hl7.org/CodeSystem/location-physical-type'


def narrative(*lines):
    return {'status': 'generated', 'div': '<div xmlns="http://www.w3.org/1999/xhtml">' +
            ''.join(f'<p>{escape(line)}</p>' for line in lines) + '</div>'}


def make_entries(result):
    """Create bundle-local identities, not enterprise patient/visit identities."""
    seed = json.dumps([result['message_metadata'], result['patient'], result['visit']],
                      sort_keys=True, separators=(',', ':'))
    def url(role):
        return 'urn:uuid:' + str(uuid5(NAMESPACE_URL, 'fimas-demo-v03:' + seed + ':' + role))

    visit = result['visit']
    patient = deepcopy(result['patient'])
    locations = []
    parent = None
    for role, key, code in [('ward', 'point_of_care', 'wa'), ('room', 'room', 'ro'), ('bed', 'bed', 'bd')]:
        name = visit[key]
        # This demo explicitly treats the point-of-care token as a ward.
        resource = {'resourceType': 'Location', 'name': name, 'mode': 'instance',
                    'physicalType': {'coding': [{'system': LOCATION_SYSTEM, 'code': code}]},
                    'text': narrative(f'{role.title()}: {name}', *([f'Part of: {parent[1]}'] if parent else []))}
        if parent:
            resource['partOf'] = {'reference': parent[0]}
        locations.append({'fullUrl': url(role), 'resource': resource})
        parent = (url(role), name)

    encounter = {
        'resourceType': 'Encounter',
        'text': narrative(f"Visit: {visit['visit_id']}", 'Class: inpatient encounter',
                          'Status: in-progress',
                          f"Location: {visit['point_of_care']} / {visit['room']} / {visit['bed']}",
                          f"Patient MRN: {patient['identifier'][0]['value']}"),
        'identifier': [{'system': VISIT_SYSTEM, 'value': visit['visit_id'],
                        'type': {'coding': [{'system': TYPE_SYSTEM, 'code': 'VN', 'display': 'Visit number'}]}}],
        'status': 'in-progress',
        'class': {'system': ACT_SYSTEM, 'code': 'IMP', 'display': 'inpatient encounter'},
        'subject': {'reference': url('patient')},
        'location': [{'location': {'reference': url('bed')}, 'status': 'active'}],
    }
    return [{'fullUrl': url('patient'), 'resource': patient},
            {'fullUrl': url('encounter'), 'resource': encounter}, *locations]


def check_references(bundle):
    """Independent local structural/relationship check for this exact demo shape.

    This is not a general FHIR validator or a source-to-target accuracy check.
    """
    issues = []
    if bundle.get('resourceType') != 'Bundle' or bundle.get('type') != 'collection':
        return ['Expected a collection Bundle']
    entries = bundle.get('entry', [])
    index = {}
    for entry in entries:
        url = entry.get('fullUrl', '')
        try:
            if not url.startswith('urn:uuid:') or str(UUID(url[9:])) != url[9:]:
                raise ValueError()
        except (ValueError, AttributeError):
            issues.append('Invalid bundle-local fullUrl')
        if url in index:
            issues.append('Duplicate fullUrl')
        index[url] = entry.get('resource', {})
    types = [e.get('resource', {}).get('resourceType') for e in entries]
    if sorted(str(t) for t in types) != ['Encounter', 'Location', 'Location', 'Location', 'Patient']:
        return issues + ['Expected one Patient, one Encounter and three Locations']
    def target(reference, expected, label):
        obj = index.get(reference)
        if obj is None:
            issues.append(f'{label}: unresolved reference')
        elif obj.get('resourceType') != expected:
            issues.append(f'{label}: wrong target resource type')
        else:
            return obj
        return {}
    def physical(resource):
        return next(iter(resource.get('physicalType', {}).get('coding', [])), {}).get('code')
    encounter = next(e['resource'] for e in entries if e['resource']['resourceType'] == 'Encounter')
    target(encounter.get('subject', {}).get('reference'), 'Patient', 'Encounter.subject')
    links = encounter.get('location', [])
    if len(links) != 1:
        return issues + ['Expected exactly one Encounter location']
    bed = target(links[0].get('location', {}).get('reference'), 'Location', 'Encounter.location')
    room = target(bed.get('partOf', {}).get('reference'), 'Location', 'Bed.partOf')
    ward = target(room.get('partOf', {}).get('reference'), 'Location', 'Room.partOf')
    if [physical(x) for x in (bed, room, ward)] != ['bd', 'ro', 'wa']:
        issues.append('Expected bed -> room -> ward hierarchy')
    if 'partOf' in ward:
        issues.append('Ward must be root of demo location hierarchy')
    return issues


def convert_bundle(text):
    prior = convert_adt(text)
    if prior['status'] != 'partial':
        return {**prior, 'bundle': None, 'reference_integrity': 'not_checked'}
    entries = make_entries(prior)
    bundle = {'resourceType': 'Bundle', 'type': 'collection', 'entry': entries}
    problems = check_references(bundle)
    if problems:
        return {**prior, 'status': 'rejected', 'patient': None, 'bundle': None,
                'field_accounting': [], 'reference_integrity': 'failed',
                'issues': [{'location': 'Bundle', 'message': p} for p in problems]}
    patient, encounter, ward, room, bed = [e['resource'] for e in entries]
    targets = {
        'PV1-2': {'Encounter.class': encounter['class'], 'Encounter.status': encounter['status']},
        'PV1-3': {'Location.ward.name': ward['name'], 'Location.room.name': room['name'],
                  'Location.bed.name': bed['name'], 'Encounter.location': encounter['location'],
                  'Location.room.partOf': room['partOf'], 'Location.bed.partOf': bed['partOf']},
        'PV1-19': {'Encounter.identifier': encounter['identifier']},
    }
    rows = deepcopy(prior['field_accounting'])
    for row in rows:
        if row['source_field'] in targets:
            row.update(status='mapped', target_elements=targets[row['source_field']])
    return {**prior, 'bundle': bundle, 'field_accounting': rows,
            'reference_integrity': 'passed',
            'derived_elements': [
                {'element': 'Encounter.status', 'rule': 'Inpatient I and no discharge field in restricted A01 profile'},
                {'element': 'Encounter.location.status', 'rule': 'Active assignment in restricted A01 profile'},
                {'element': 'Location.physicalType', 'rule': 'Demo point of care is a ward; room and bed follow PV1-3 hierarchy'},
                {'element': 'Bundle.entry.fullUrl', 'rule': 'Deterministic bundle-local UUID; not enterprise identity'},
                {'element': 'Encounter.subject', 'rule': 'References the Patient from the same input message'},
                {'element': 'Encounter.identifier.system', 'rule': 'DEMO visit namespace distinct from MRN namespace'},
                {'element': 'Resource.text', 'rule': 'Generated human-readable narratives'},
            ],
            'limitations': ['Collection Bundle only; no FHIR message or transaction semantics',
                            'EVN deferred; MSH retained as report metadata',
                            'No Encounter.period inferred from event or message timestamps',
                            'Synthetic namespace and bundle-local location identity only',
                            'Local profile checks, not full HL7 V2 conformance'],
            'fhir_conformance': 'not_checked'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?', type=Path, default=ROOT / 'datasets/hl7v2/adt_001.hl7')
    parser.add_argument('--out-dir', type=Path, default=ROOT / 'reports')
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    bundle_path = args.out_dir / 'adt_bundle.json'
    report_path = args.out_dir / 'adt_bundle_assurance.json'
    if args.source.resolve() in (bundle_path.resolve(), report_path.resolve()):
        parser.exit(2, 'Input must not be an output file\n')
    try:
        result = convert_bundle(args.source.read_bytes().decode('utf-8'))
        code = 0 if result['status'] == 'partial' else 1
    except (OSError, UnicodeError) as exc:
        result = {'status': 'rejected', 'bundle': None, 'field_accounting': [],
                  'issues': [{'location': 'input', 'message': str(exc)}],
                  'reference_integrity': 'not_checked', 'fhir_conformance': 'not_checked'}
        code = 2
    if result['bundle'] is None:
        bundle_path.unlink(missing_ok=True)
    else:
        bundle_path.write_text(json.dumps(result['bundle'], indent=2) + '\n', encoding='utf-8')
    report_path.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print('Message status:', result['status'])
    print('Resources generated:', len(result['bundle']['entry']) if result['bundle'] else 0)
    print('Mapped accounting records:', sum(r['status'] == 'mapped' for r in result['field_accounting']))
    print('Deferred FHIR mappings:', sum(r['status'] == 'deferred_fhir_mapping' for r in result['field_accounting']))
    print('Reference integrity:', result['reference_integrity'])
    print('Issues:', len(result['issues']))
    print('FHIR conformance:', result['fhir_conformance'])
    print('Assurance report:', report_path.name)
    for issue in result['issues']:
        print(f"{issue['location']}: {issue['message']}")
    return code


if __name__ == '__main__':
    raise SystemExit(main())
