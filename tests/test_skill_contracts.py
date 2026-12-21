"""Regression checks that documentation drift is detected without a running host."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('validate_skills', ROOT / 'scripts/validate_skills.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class SkillContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / 'skills', self.root / 'skills')
        for name in ('metashape_mcp_server.py', 'pyproject.toml'):
            shutil.copyfile(ROOT / name, self.root / name)
        self.skill = self.root / 'skills/metashape-processing'

    def test_current_library_matches_tools(self):
        errors, protocols, tools = validator.validate(self.root)
        self.assertEqual([], errors)
        self.assertEqual(20, protocols)
        self.assertEqual(122, tools)

    def test_unknown_tool_is_detected(self):
        path = self.skill / 'catalog.json'
        data = json.loads(path.read_text())
        data['protocols'][0]['tools'].append('invented_export_raster')
        path.write_text(json.dumps(data))
        errors, _, _ = validator.validate(self.root)
        self.assertTrue(any('unknown MCP tool invented_export_raster' in e for e in errors))

    def test_wrong_call_argument_and_missing_required_are_detected(self):
        path = self.skill / 'references/examples.json'
        path.write_text(json.dumps([{'tool': 'prepare_chunk_alignment',
                                     'arguments': {'reference_chunk': 101}}]))
        errors, _, _ = validator.validate(self.root)
        self.assertTrue(any('unsupported arguments' in e for e in errors))
        self.assertTrue(any('missing required arguments' in e for e in errors))

    def test_nonportable_link_is_detected(self):
        with (self.skill / 'SKILL.md').open('a') as stream:
            stream.write('\n[missing](references/nonexistent.md)\n')
        errors, _, _ = validator.validate(self.root)
        self.assertTrue(any('broken/nonportable link' in e for e in errors))

    def test_version_drift_requires_review(self):
        path = self.skill / 'catalog.json'
        data = json.loads(path.read_text())
        data['mcp_version'] = '0.0.0'
        path.write_text(json.dumps(data))
        errors, _, _ = validator.validate(self.root)
        self.assertTrue(any('MCP version changed' in e for e in errors))


if __name__ == '__main__':
    unittest.main()
