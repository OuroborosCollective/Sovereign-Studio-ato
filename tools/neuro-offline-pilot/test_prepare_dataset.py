import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from prepare_dataset import prepare


def case(name, family):
    return dict(case_id=name, family=family, source_revision='a'*40,
                evidence_url='https://github.com/example/project/commit/'+'a'*40,
                evidence_sha256='b'*64, export_approved=True,
                prompt='Test question '+name, answer='Test answer '+name)


class PrepareDatasetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.train = self.root/'train.jsonl'
        self.holdout = self.root/'holdout.jsonl'
        self.out = self.root/'out'

    def write(self, train, holdout):
        for path, rows in ((self.train, train), (self.holdout, holdout)):
            path.write_text(''.join(json.dumps(r)+'\n' for r in rows), encoding='utf-8')

    def test_explicit_export_only_and_reproducible_manifest(self):
        self.write([case('t','family-a')], [case('h','family-b')])
        report = prepare(self.train, self.holdout)
        self.assertFalse(self.out.exists())
        self.assertEqual(report['counts'], {'train':1,'holdout':1})
        self.assertEqual(report, prepare(self.train, self.holdout, self.out))
        row = json.loads((self.out/'train.jsonl').read_text())
        self.assertEqual(set(row), {'messages'})
        self.assertEqual([m['role'] for m in row['messages']], ['user','assistant'])
        self.assertEqual(json.loads((self.out/'manifest.json').read_text()), report)
        with self.assertRaises(ValueError):
            prepare(self.train, self.holdout, self.out)

    def test_unapproved_or_malformed_input_fails_without_output(self):
        for changes in ({'export_approved':False}, {'source_revision':'bad'},
                        {'evidence_sha256':'invalid'}, {'extra':'unknown'},
                        {'prompt':'x'*6001}, {'evidence_url':'http://example.org'}):
            t = case('t','a'); t.update(changes)
            self.write([t], [case('h','b')])
            with self.assertRaises(ValueError):
                prepare(self.train, self.holdout, self.out)
            self.assertFalse(self.out.exists())

    def test_family_and_duplicate_prompt_leakage_fails(self):
        t = case('t','a')
        for h in (case('h','a'), case('t','b'), dict(case('h','b'),prompt=t['prompt'])):
            self.write([t],[h])
            with self.assertRaises(ValueError):
                prepare(self.train, self.holdout)

    def test_empty_split_and_input_size_fail(self):
        self.write([], [case('h','b')])
        with self.assertRaises(ValueError):
            prepare(self.train,self.holdout)
        self.train.write_bytes(b'x'*(1024*1024+1))
        with self.assertRaises(ValueError):
            prepare(self.train,self.holdout)

    def test_manifest_distinguishes_asserted_provenance(self):
        self.write([case('t','a')],[case('h','b')])
        report = prepare(self.train,self.holdout)
        self.assertFalse(report['source_evidence_independently_verified'])
        self.assertFalse(report['secret_free_guaranteed'])
        self.assertEqual(len(report['output_sha256']['train.jsonl']),64)

    def test_hash_matches_export_and_input(self):
        self.write([case('t','a')],[case('h','b')])
        report = prepare(self.train,self.holdout,self.out)
        self.assertEqual(report['input_sha256']['train'], hashlib.sha256(self.train.read_bytes()).hexdigest())
        self.assertEqual(report['output_sha256']['train.jsonl'], hashlib.sha256((self.out/'train.jsonl').read_bytes()).hexdigest())

    def test_total_limit_duplicate_key_and_boolean_only_approval(self):
        self.write([case('t'+str(i),'a') for i in range(128)],[case('h','b')])
        with self.assertRaises(ValueError):
            prepare(self.train,self.holdout,self.out)
        t=case('t','a'); t['export_approved']=1
        self.write([t],[case('h','b')])
        with self.assertRaises(ValueError):
            prepare(self.train,self.holdout,self.out)
        t['export_approved']=True
        self.train.write_text(json.dumps(t)[:-1]+', \"export_approved\": true}\n', encoding='utf-8')
        with self.assertRaises(ValueError):
            prepare(self.train,self.holdout,self.out)
        self.assertFalse(self.out.exists())

if __name__ == '__main__':
    unittest.main()
