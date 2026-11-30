import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from forgaryon_claude import execute, template, ROOT
from instalar_forgaryon import install
from tool_dispatch import dispatch

class ClaudeAdapterTests(unittest.TestCase):
    def test_historical_replay_exact(self):
        p=json.loads((ROOT/'calibration/historical_project.json').read_text())
        r=execute('replay',{'project':p})
        self.assertTrue(r['ok']);self.assertEqual(r['result']['totals']['sale_total'],'162710.49')
    def test_legacy_cannot_be_new_quote(self):
        p=json.loads((ROOT/'budget_examples/base_project.json').read_text())
        self.assertFalse(execute('calculate',{'project':p})['ok'])
    def test_new_project_with_pending_compliance_is_provisional(self):
        p=json.loads((ROOT/'compliance_examples/cafe_project.json').read_text())
        r=execute('calculate',{'project':p})
        self.assertTrue(r['ok']);self.assertTrue(r['provisional'])
        self.assertEqual(r['result']['compliance_analysis']['status'],'REVIEW')
    def test_template_blocks_until_evidence_is_filled(self):
        r=execute('calculate',{'project':template()})
        self.assertFalse(r['ok']);self.assertIsNone(r['result']['totals'])
    def test_electrical_payload(self):
        r=execute('electrical',{'equipment':[{'kw':'2','count':1,'hours_per_day':8,'duty_cycle':'.5','simultaneity':1}]})
        self.assertEqual(r['result']['daily_kwh'],'8.0')
    def test_compare_full_current_projects(self):
        p=json.loads((ROOT/'compliance_examples/cafe_project.json').read_text())
        q=copy.deepcopy(p);q['alternative_reason']='Test identical scope'
        self.assertEqual(execute('compare',{'base':p,'candidate':q})['result']['saving_total_mxn'],'0.00')
    def test_invalid_tool_name_and_missing_payload(self):
        self.assertFalse(dispatch('shell',{})['ok'])
        self.assertFalse(dispatch('forgaryon_execute',{'operation':'calculate'})['ok'])
    def test_cli_from_another_directory(self):
        with tempfile.TemporaryDirectory() as td:
            inp=Path(td)/'q.json';inp.write_text(json.dumps({'generator':{'kind':'area','length':2,'width':3}}))
            r=subprocess.run([sys.executable,str(ROOT/'forgaryon_claude.py'),'quantity','--input',str(inp)],cwd=td,capture_output=True,text=True)
            self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['result']['quantity'],'6')
    def test_cli_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'existing.json';out.write_text('original')
            r=subprocess.run([sys.executable,str(ROOT/'forgaryon_claude.py'),'init','--output',str(out)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(out.read_text(),'original')
    def test_installer_verifies_hash_before_writing(self):
        with tempfile.TemporaryDirectory() as td:
            dest=Path(td)/'new'
            with self.assertRaises(ValueError):install({'files':[{'path':'a.py','text':'a','sha256':'bad'}]},dest)
            self.assertFalse(dest.exists())
    def test_installer_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):install({'files':[{'path':'../a.py','text':'','sha256':hashlib.sha256(b'').hexdigest()}]},Path(td)/'new')
    def test_installer_round_trip(self):
        with tempfile.TemporaryDirectory() as td:
            text='print("á")\n';data={'files':[{'path':'core/a.py','text':text,'sha256':hashlib.sha256(text.encode()).hexdigest()}]}
            dest=Path(td)/'new';r=install(data,dest)
            self.assertEqual(r['files'],1);self.assertEqual((dest/'core/a.py').read_text(),text)

if __name__=='__main__':unittest.main()
