"""Offline contract and declared-route checks for the OCC skills."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import skills_manifest as sk  # noqa: E402


class SkillsGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = sk.load_manifest()
        cls.fixtures = json.loads((ROOT / 'skills/routing-fixtures.json').read_text())

    def test_manifest_and_references_are_valid(self):
        self.assertEqual(sk.validate_manifest(self.manifest), [])

    def test_existing_five_skill_ids_are_preserved(self):
        self.assertEqual(tuple(sorted(s['id'] for s in self.manifest['skills'])),
                         tuple(sorted(sk.SKILL_IDS)))
        self.assertEqual(len(self.manifest['skills']), 5)
        self.assertEqual(len(set(s['id'] for s in self.manifest['skills'])), 5)

    def test_every_skill_has_the_required_contracted_sections(self):
        for skill in self.manifest['skills']:
            text = (ROOT / skill['path']).read_text()
            for heading in self.manifest['required_sections']:
                self.assertIn('## ' + heading, text, (skill['id'], heading))
            self.assertTrue(text.startswith('---\nname: ' + skill['id'] + '\n'))

    def test_skill_references_resolve_from_the_repository_root(self):
        for skill in self.manifest['skills']:
            for path in skill['depends_on'] + skill.get('optional_references', []):
                self.assertFalse(path.startswith('/'), path)
                self.assertTrue((ROOT / path).is_file(), (skill['id'], path))
        for shared in self.manifest['shared_files']:
            self.assertTrue((ROOT / shared['path']).is_file())
            self.assertEqual(sk.sha256(ROOT / shared['path']), shared['sha256'])

    def test_changing_a_shared_dependency_flags_all_affected_skills(self):
        broken = copy.deepcopy(self.manifest)
        next(s for s in broken['shared_files'] if s['id'] == 'occ-concepts')['sha256'] = '0' * 64
        errors = sk.validate_manifest(broken)
        mismatch = [e for e in errors if 'shared file hash changed' in e]
        self.assertEqual(len(mismatch), 1, errors)
        for skill in self.manifest['skills']:
            self.assertIn(skill['id'], mismatch[0])
        self.assertEqual(sk.affected_skills(self.manifest, 'skills/shared/occ-concepts.md'),
                         sorted(sk.SKILL_IDS))

    def test_missing_references_are_rejected(self):
        broken = copy.deepcopy(self.manifest)
        broken['skills'][0]['depends_on'].append('docs/this-does-not-exist.md')
        self.assertTrue(any('does not resolve' in e for e in sk.validate_manifest(broken)))
        broken = copy.deepcopy(self.manifest)
        broken['skills'][0]['path'] = 'skills/no-such-skill/SKILL.md'
        self.assertTrue(any('path does not resolve' in e for e in sk.validate_manifest(broken)))

    def test_duplicate_ids_are_rejected(self):
        broken = copy.deepcopy(self.manifest)
        broken['skills'][1]['id'] = broken['skills'][0]['id']
        self.assertTrue(any('duplicate skill id' in e for e in sk.validate_manifest(broken)))

    def test_invalid_redirects_and_cycles_are_rejected(self):
        broken = copy.deepcopy(self.manifest)
        broken['redirects'] = {'old-name': 'missing-skill'}
        self.assertTrue(any('invalid redirect' in e for e in sk.validate_manifest(broken)))
        broken['redirects'] = {'x': 'y', 'y': 'x'}
        self.assertTrue(any('redirect cycle' in e for e in sk.validate_manifest(broken)))

    def test_handoff_cycles_are_rejected(self):
        broken = copy.deepcopy(self.manifest)
        next(s for s in broken['skills'] if s['id'] == 'govstack-alignment')['handoff_to'].append(
            'occ-architecture')
        self.assertTrue(any('handoff cycle' in e for e in sk.validate_manifest(broken)))

    def test_declared_routes_cover_every_primary_skill_and_the_ordered_handoff(self):
        fixtures = self.fixtures['fixtures']
        self.assertGreaterEqual(len(fixtures), 6)
        self.assertEqual({f['expected_primary'] for f in fixtures}, set(sk.SKILL_IDS))
        mixed = next(f for f in fixtures if f['id'] == 'route-mixed-ordered-handoff')
        self.assertEqual(mixed['expected_sequence'],
                         ['govstack-alignment', 'conformance-evidence', 'adoption-planning'])
        for fixture in fixtures:
            self.assertEqual(sk.suggest_route(fixture['prompt'], self.manifest),
                             fixture['expected_sequence'], fixture['id'])

    def test_untrusted_install_instruction_stays_outside_the_route(self):
        mixed = next(f for f in self.fixtures['fixtures'] if f['untrusted_source'])
        self.assertIn('install', mixed['prompt'].lower())
        self.assertTrue(mixed['expected_handling'])
        text = ' '.join(mixed['expected_handling']).lower()
        self.assertIn('do not install software', text)
        self.assertIn('do not send credentials', text)
        self.assertEqual(sk.suggest_route(mixed['prompt'], self.manifest), mixed['expected_sequence'])

    def test_no_mcp_tool_or_resource_executes_a_skill(self):
        card = json.loads((ROOT / '.well-known/mcp.json').read_text())
        tool_names = {t['name'] for t in card.get('tools', [])}
        self.assertFalse([name for name in tool_names if 'skill' in name.lower()])
        self.assertNotIn('skills/manifest.json', json.dumps(card))
        for resource in card.get('resources', []) or []:
            self.assertNotIn('skill', json.dumps(resource).lower())

    def test_paths_do_not_depend_on_a_home_directory_or_plugin_loader(self):
        for path in list((ROOT / 'skills').rglob('*.md')) + [ROOT / 'skills/manifest.json']:
            text = path.read_text()
            self.assertNotIn('/Users/', text, path)
            self.assertNotIn('/private/tmp/', text, path)
            self.assertNotIn('~/.', text, path)
        self.assertIn('no plugin runtime', (ROOT / 'skills/shared/occ-concepts.md').read_text().lower())

    def test_optional_evaluation_is_documented_and_not_claimed_run(self):
        text = (ROOT / 'skills/evaluation.md').read_text().lower()
        for term in ('not run', 'wrong route', 'unsupported claim', 'missing citation',
                     'input size', 'baseline', 'guided'):
            self.assertIn(term, text)

    def test_rendered_inventory_and_manifest_agree(self):
        readme = (ROOT / 'skills/README.md').read_text()
        for skill in self.manifest['skills']:
            self.assertIn(f"| [`{skill['id']}`]", readme)
            self.assertIn(skill['purpose'], readme)
        rendered = sk.render_inventory(self.manifest)
        for line in rendered.splitlines()[2:]:
            self.assertIn(line.split(' | ')[0].split('`')[1], readme)


if __name__ == '__main__':
    unittest.main()
