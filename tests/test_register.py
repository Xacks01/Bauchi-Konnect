import copy
import unittest

from jurisdiction import EXCLUDED, OUTCOMES, Register, fictional_examples, load_register


class RegisterTest(unittest.TestCase):
    def test_provisional_and_fictional_registers(self):
        register=load_register()
        self.assertEqual(len(register.intake_ids),16)
        for key in register.intake_ids:
            self.assertEqual(register.resolve(key,'Broken public facility','municipal_service','Dawaki','Example',True)['outcome'],'unverified')
        examples=fictional_examples()
        self.assertEqual([x['decision']['outcome'] for x in examples],list(OUTCOMES))
        self.assertTrue(all(x['decision']['fictional'] for x in examples))

    def test_every_funding_exclusion(self):
        register=load_register()
        for activity in EXCLUDED:
            self.assertEqual(register.resolve('markets_commercial',activity=activity)['outcome'],'excluded')
        self.assertEqual(register.resolve('street_addressing','Our road needs a name and house numbers')['outcome'],'unverified')

    def test_exact_ownership_and_lifecycle(self):
        base=load_register()
        rows=copy.deepcopy(list(base.services.values()))
        row=next(r for r in rows if r['id']=='public_conveniences')
        row.update(lifecycle='active',verification_status='verified',jurisdiction='direct_council',
                   grant_eligibility='eligible',service_owner='Bauchi Local Government Council',
                   mandate_evidence='Synthetic example evidence',council_procedure='Synthetic procedure',
                   approval={'reference':'Synthetic reference','approved_by':'Synthetic reviewer','approved_on':'2026-11-27'},
                   geographic_coverage={'lga':'Bauchi','wards':['Dawaki'],'assets':[{'ward':'Dawaki','name':'Fictional facility'}]})
        def resolve(ward='Dawaki', asset='Fictional facility', confirmed=True):
            register=Register({'revision':'test','sources':base.sources,'services':rows})
            return register.resolve(row['id'],'Public toilet issue','municipal_service',ward,asset,confirmed)
        self.assertEqual(resolve()['outcome'],'direct_council')
        self.assertTrue(resolve()['administrative_routing_allowed'])
        self.assertFalse(resolve(confirmed=False)['administrative_routing_allowed'])
        self.assertEqual(resolve(asset='Different facility')['outcome'],'unverified')
        self.assertEqual(resolve(ward='Majidadi A')['outcome'],'unverified')
        row['lifecycle']='suspended'
        self.assertEqual(resolve()['outcome'],'unverified')
        row['lifecycle']='removed'
        self.assertNotIn(row['id'],Register({'revision':'test','sources':base.sources,'services':rows}).intake_ids)

    def test_configured_exclusions_are_not_available_for_intake(self):
        base=load_register()
        records=copy.deepcopy(list(base.services.values()))
        row=next(r for r in records if r['id']=='public_conveniences')
        row['grant_eligibility']='excluded'
        register=Register({'revision':'test','sources':base.sources,'services':records})
        self.assertNotIn(row['id'],register.intake_ids)
        self.assertEqual(register.resolve(row['id'])['outcome'],'excluded')
