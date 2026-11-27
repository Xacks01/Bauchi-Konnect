"""Configuration-driven authority gate. Routing decisions never come from the model."""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).parent
OUTCOMES = ('direct_council', 'shared', 'external_referral', 'unverified', 'excluded')
ACTIVITIES = ('municipal_service', 'transportation', 'traffic_management', 'road_safety',
              'electoral_activity', 'political_campaigning', 'lobbying', 'uncertain')
EXCLUDED = frozenset(ACTIVITIES[1:-1])
EXCLUSION_PATTERNS = {
    'transportation': r'\b(road (?:repair|construction|resurfacing|maintenance)|potholes?|bus (?:routes?|schedules?|services?|fares?)|transport fares?|gyaran (?:hanya|titi)|sufuri)\b',
    'traffic_management': r'\b(traffic lights?|traffic management|traffic signals?|traffic congestion|cunkoson ababen hawa)\b',
    'road_safety': r'\b(road safety|speed bumps?|pedestrian crossing|road signs?|traffic accidents?|tsaron hanya)\b',
    'electoral_activity': r'\b(electoral registration|voter registration|voter cards?|polling (?:stations?|units?)|election monitoring|zaɓe|zabe)\b',
    'political_campaigning': r'\b(political campaign(?:ing)?|campaign rally|vote for|kamfen)\b',
    'lobbying': r'\b(lobby(?:ing)?|lobby (?:lawmakers|officials))\b',
}
PATTERNS = {key: re.compile(pattern,re.I) for key,pattern in EXCLUSION_PATTERNS.items()}
LEGACY = {'Waste collection':'environmental_sanitation','Drainage':'drainage_sewage',
          'Water supply':'water_hygiene','Street lighting':'public_spaces','Public safety':'other_uncertain',
          'Roads':'other_uncertain','Needs review':'other_uncertain'}


class Register:
    def __init__(self, data, fictional=False):
        self.revision = data['revision']
        self.sources = data['sources']
        self.fictional = fictional
        self.services = {}
        for row in data['services']:
            key = row['id']
            if not re.fullmatch(r'[a-z][a-z0-9_]{0,60}', key) or key in self.services:
                raise ValueError('Invalid or duplicate service ID')
            if row['jurisdiction'] not in OUTCOMES or row['lifecycle'] not in ('draft','active','suspended','removed'):
                raise ValueError('Invalid register status: '+key)
            for name in ('verification_status','grant_eligibility','statutory_authority','service_owner',
                         'operational_responsibility','geographic_coverage','mandate_evidence',
                         'council_procedure','approval','referral','parties','photo_allowed','labels','description'):
                if name not in row:
                    raise ValueError('Missing register field '+name+' on '+key)
            self.services[key] = row
        if 'other_uncertain' not in self.services or self.services['other_uncertain']['lifecycle'] == 'removed':
            raise ValueError('Retain the other_uncertain fallback')

    @property
    def intake_ids(self):
        return [key for key,row in self.services.items() if row['lifecycle'] in ('draft','active')
                and row['grant_eligibility'] != 'excluded' and row['jurisdiction'] != 'excluded']

    def category(self, value):
        key = LEGACY.get(value,value)
        return key if key in self.services else 'other_uncertain'

    def resolve(self, service_id, description='', activity='uncertain', ward='', location='', confirmed=False):
        """An approved record must match the exact asset and ward. Human confirmation authorises a recommendation only."""
        row = self.services.get(service_id)
        reason = 'Service or responsible authority needs human verification.'
        decision = 'unverified'
        detected = [key for key, pattern in PATTERNS.items() if pattern.search(description)]
        if activity in EXCLUDED:
            detected.append(activity)
        if detected or (row and (row['grant_eligibility']=='excluded' or row['jurisdiction']=='excluded')):
            decision, reason = 'excluded', 'Reported activity is excluded from the funded intervention.'
        elif row and service_id != 'other_uncertain':
            route = row['jurisdiction']
            coverage = row['geographic_coverage']
            approval = row['approval'] or {}
            expected = 'fictional_verified' if self.fictional else 'verified'
            evidence = (row['verification_status']==expected and
                        all(isinstance(row[key],str) and row[key].strip() for key in (
                            'service_owner','operational_responsibility','mandate_evidence','council_procedure')) and
                        row['statutory_authority'].get('reference') and
                        all(isinstance(approval.get(k),str) and approval[k].strip() for k in ('reference','approved_on','approved_by')))
            exact_asset = (coverage.get('lga')=='Bauchi' and ward in coverage.get('wards',[]) and
                           {'ward':ward,'name':location} in coverage.get('assets',[]))
            referral = row['referral']
            complete = ((route == 'direct_council' and row['service_owner']=='Bauchi Local Government Council') or
                        (route == 'shared' and 'Bauchi Local Government Council' in row['parties']
                         and len(set(row['parties'])) >= 2) or
                        (route == 'external_referral' and referral.get('recipient') and referral.get('procedure')))
            eligible = row['grant_eligibility']=='eligible' or (
                route=='external_referral' and row['grant_eligibility']=='referral_only')
            if row['lifecycle']=='active' and evidence and exact_asset and complete and eligible:
                decision,reason=route,'The register contains a matching approved scope and procedure.'
            elif row['lifecycle'] in ('suspended','removed'):
                reason='This service is suspended or retired.'
        return {'outcome':decision,'reason':reason,'registry_revision':self.revision,
                'service_id':service_id,'flagged_activities':sorted(set(detected)),
                'administrative_routing_allowed':bool(confirmed and not self.fictional and decision in OUTCOMES[:3]),
                'fictional':self.fictional}


def load_register(path=None):
    file = Path(path or os.getenv('SERVICE_REGISTER_PATH', ROOT/'service_register.json'))
    return Register(json.loads(file.read_text()))


def fictional_examples():
    data=json.loads((ROOT/'jurisdiction_demo.json').read_text())
    demo=Register({'revision':'fictional-examples-1','sources':{},'services':data['services']},fictional=True)
    return [{**{k: example[k] for k in ('title','description')},'decision':demo.resolve(
        example['service_id'],example['description'],example.get('activity','municipal_service'),
        example['ward'],example['location'],confirmed=True)} for example in data['examples']]
