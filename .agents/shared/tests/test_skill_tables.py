#!/usr/bin/env python3
# Copyright 2026 Ooi Pin Jun
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Check that the two docs tables cover the skills on disk."""

import re
import unittest

from test_markdown_links import ROOT, without_fences


SKILL_ROW = re.compile(r'^ {0,3}\|\s*(?:\d+\.\s+)?`\$(systematic-review(?:-[a-z0-9]+)*)`\s*\|')
README_SECTION = '## Every skill: what it teaches, uses, and produces'


def listed_skills(text):
    return {match[1] for line in text.splitlines() if (match := SKILL_ROW.match(line))}


class SkillTableTests(unittest.TestCase):
    def test_every_skill_is_listed_in_the_docs(self):
        expected = {p.name for p in (ROOT / '.agents' / 'skills').glob('systematic-review*')
                    if p.is_dir()}
        readme = without_fences((ROOT / 'README.md').read_text(encoding='utf-8')).splitlines()
        self.assertIn(README_SECTION, readme, 'README.md: missing skill table section')
        start = readme.index(README_SECTION) + 1
        end = next((i for i in range(start, len(readme)) if re.match(r'^#{1,2}\s', readme[i])),
                   len(readme))
        pipeline = without_fences((ROOT / 'docs/pipeline-map.md').read_text(encoding='utf-8'))
        for name, text in [('README.md', '\n'.join(readme[start:end])),
                           ('docs/pipeline-map.md', pipeline)]:
            with self.subTest(document=name):
                actual = listed_skills(text)
                missing = ', '.join(sorted(expected - actual)) or 'none'
                extra = ', '.join(sorted(actual - expected)) or 'none'
                self.assertEqual(expected, actual, f'{name}: missing skills: {missing}; '
                                                 f'unknown skills: {extra}')


if __name__ == '__main__':
    unittest.main()
