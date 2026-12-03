"""Print the README for the roger-emr copy (design-systems/demos/medications/README.md).

Same as README.md minus every link to the personal kurejas mirror: roger-emr carries no kurejas links.
Usage: python3 tools/roger_readme.py > <roger-emr>/design-systems/demos/medications/README.md
"""
import pathlib, re, sys

s = (pathlib.Path(__file__).resolve().parent.parent / 'README.md').read_text()
a = s.index('**▶ Live demo'); b = s.index('\n\n', s.index('Desktop Chrome, Safari or Firefox', a)) + 2
s = s[:a] + ('**Open it:** check out this branch and open `design-systems/demos/medications/index.html` in Chrome, Safari or Firefox '
             '(1280 px or wider). Every page is self-contained, so it works straight from disk, no server needed. '
             'A shareable Roger link (roger-labs-inc.github.io) needs a Pages-enabled repo in the Roger-Labs-Inc org.\n\n') + s[b:]
s = re.sub(r'\nLive preview: [^\n]*\n', '\n', s)
assert 'kurejas' not in s.lower(), 'kurejas link left in the Roger README'
sys.stdout.write(s)
