import importlib.util, unittest, tempfile, json
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('acfkit',ROOT/'tools/kit.py'); kit=importlib.util.module_from_spec(spec);spec.loader.exec_module(kit)
class Bootstrap(unittest.TestCase):
    def test_structure(self):kit.validate()
    def test_challenges(self):kit.challenges()
    def test_bad_schema(self):
        import jsonschema
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json';p.write_text('{}')
            with self.assertRaises(jsonschema.ValidationError):kit.validate_one(p,'project_brief')
    def test_task_overlap(self):
        def task(i,path):return {'task_id':str(i),'objective':'teste','project_id':'ACF','assigned_to':'teste','inputs':{},'constraints':{'editable_paths':[path],'forbidden_paths':[],'max_iterations':1},'acceptance':['test'],'outputs':[],'depends_on':[],'status':'in_progress','evidence':[],'decision_refs':[]}
        with tempfile.TemporaryDirectory() as d:
            temp=Path(d); (temp/'data/tasks').mkdir(parents=True);(temp/'schemas').mkdir();
            (temp/'schemas/task_contract.schema.json').write_bytes((ROOT/'schemas/task_contract.schema.json').read_bytes())
            for i,path in enumerate(['game/player','game/player/controller.gd']): (temp/f'data/tasks/{i}.json').write_text(json.dumps(task(i,path)))
            with patch.object(kit,'ROOT',temp):
                with self.assertRaisesRegex(ValueError,'Ownership collision'):kit.tasks()
    def test_seed_concepts_distinct(self):
        m=kit.read(ROOT/'references/CA/manifest.json');self.assertEqual(len(m),6);self.assertEqual(len({x['sha256'] for x in m}),6)
if __name__=='__main__':unittest.main()
