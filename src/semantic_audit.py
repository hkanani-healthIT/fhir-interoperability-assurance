"""Independent semantic checks for the restricted v0.4 synthetic profile.
Does not read transformation rules or trust the converter's mapping trace.
"""
from datetime import date
from xml.etree import ElementTree as ET
from src.adt_parser import convert_adt
from src.bundle_parser import check_references


def audit_bundle(source, bundle):
    # Shared source-profile gate; never use its transformed values as the oracle.
    gate = convert_adt(source)
    if gate['status'] != 'partial':
        return {'status': 'not_checked', 'checks': [], 'issues': gate['issues']}
    checks = []

    def check(label, expected, actual):
        checks.append({'check': label, 'expected': expected, 'actual': actual,
                       'status': 'passed' if expected == actual else 'failed'})

    def get(obj, *keys):
        try:
            for key in keys:
                obj = obj[key]
            return obj
        except (KeyError, IndexError, TypeError):
            return None

    # Independent raw-field extraction for this already accepted four-segment input.
    segments = {line[:3]: line.split('|') for line in source.splitlines() if line}
    pid, pv = segments['PID'], segments['PV1']
    mrn, _, _, authority, id_type = pid[3].split('^')
    family, given = pid[5].split('^')
    dob = date.fromisoformat(pid[7]).isoformat()
    gender = {'M': 'male', 'F': 'female', 'O': 'other', 'U': 'unknown'}[pid[8]]
    visit, _, _, visit_authority, visit_type = pv[19].split('^')
    ward_name, room_name, bed_name = pv[3].split('^')
    # Fixed reviewed demo contract, deliberately not read from executable rules.
    mrn_system = {'DEMO': 'https://example.org/demo/mrn'}[authority]
    visit_system = {'DEMO': 'https://example.org/demo/visit'}[visit_authority]
    try:
        ref_issues = check_references(bundle)
    except (AttributeError, KeyError, IndexError, TypeError, ValueError):
        ref_issues = ['Malformed Bundle shape']
    check('Bundle reference integrity', [], ref_issues)
    entries = get(bundle, 'entry')
    if not isinstance(entries, list):
        entries = []
    resources = [get(e, 'resource') for e in entries]
    def find(kind, physical=None):
        matches = [r for r in resources if get(r, 'resourceType') == kind and
                   (physical is None or get(r, 'physicalType', 'coding', 0, 'code') == physical)]
        return matches[0] if len(matches) == 1 else {}
    p, e = find('Patient'), find('Encounter')
    ward, room, bed = (find('Location', c) for c in ('wa', 'ro', 'bd'))
    type_system = 'http://terminology.hl7.org/CodeSystem/v2-0203'
    location_system = 'http://terminology.hl7.org/CodeSystem/location-physical-type'
    for label, obj, path, expected in [
        ('PID-3.1 -> Patient identifier', p, ('identifier',0,'value'), mrn),
        ('PID-3.4 -> Patient namespace', p, ('identifier',0,'system'), mrn_system),
        ('PID-3.5 -> Patient identifier type', p, ('identifier',0,'type','coding',0,'code'), id_type),
        ('Patient identifier coding system', p, ('identifier',0,'type','coding',0,'system'), type_system),
        ('PID-5.1 -> Family', p, ('name',0,'family'), family),
        ('PID-5.2 -> Given', p, ('name',0,'given'), [given]),
        ('PID-7 -> Birth date', p, ('birthDate',), dob),
        ('PID-8 -> Gender', p, ('gender',), gender),
        ('PV1-19.1 -> Visit identifier', e, ('identifier',0,'value'), visit),
        ('PV1-19.4 -> Visit namespace', e, ('identifier',0,'system'), visit_system),
        ('PV1-19.5 -> Visit identifier type', e, ('identifier',0,'type','coding',0,'code'), visit_type),
        ('Visit identifier coding system', e, ('identifier',0,'type','coding',0,'system'), type_system),
        ('PV1-2 -> Encounter class', e, ('class','code'), 'IMP'),
        ('Encounter class coding system', e, ('class','system'), 'http://terminology.hl7.org/CodeSystem/v3-ActCode'),
        ('Restricted A01 -> Encounter status', e, ('status',), 'in-progress'),
        ('Assigned location status', e, ('location',0,'status'), 'active'),
        ('PV1-3.1 -> Ward', ward, ('name',), ward_name),
        ('PV1-3.2 -> Room', room, ('name',), room_name),
        ('PV1-3.3 -> Bed', bed, ('name',), bed_name),
    ]:
        check(label, expected, get(obj, *path))
    for role, obj in [('Ward',ward),('Room',room),('Bed',bed)]:
        check(role+' coding system', location_system, get(obj,'physicalType','coding',0,'system'))
    check('No invented Encounter period', False, 'period' in e)
    for role, obj in [('Patient',p),('Encounter',e)]:
        ids = get(obj, 'identifier')
        check(role+' identifier cardinality', 1, len(ids) if isinstance(ids,list) else None)
    # The narratives must agree with the reviewed source semantics too.
    def narrative_lines(obj):
        try:
            root = ET.fromstring(obj['text']['div'])
            ns = '{http://www.w3.org/1999/xhtml}'
            if root.tag != ns+'div' or obj['text']['status'] != 'generated':
                return None
            return [''.join(node.itertext()) for node in root if node.tag == ns+'p']
        except (KeyError, TypeError, ET.ParseError):
            return None
    for role, obj, lines in [
        ('Patient',p,[f'Patient: {given} {family}',f'Medical record number: {mrn}',f'Identifier system: {mrn_system}',f'Date of birth: {dob}',f'Administrative gender: {gender}']),
        ('Encounter',e,[f'Visit: {visit}','Class: inpatient encounter','Status: in-progress',f'Location: {ward_name} / {room_name} / {bed_name}',f'Patient MRN: {mrn}']),
        ('Ward',ward,[f'Ward: {ward_name}']),('Room',room,[f'Room: {room_name}',f'Part of: {ward_name}']),('Bed',bed,[f'Bed: {bed_name}',f'Part of: {room_name}'])]:
        check(role+' narrative', lines, narrative_lines(obj))
    issues = [{'location': row['check'], 'message': 'Candidate differs from reviewed source expectation'}
              for row in checks if row['status'] == 'failed']
    return {'status': 'failed' if issues else 'passed', 'checks': checks, 'issues': issues}
