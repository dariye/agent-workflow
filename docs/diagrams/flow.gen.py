# This generator imports the excalidraw-diagrams skill from ~/.claude/skills/, outside this repo.
# clean_svg.py drops the embedded font and rounds numbers so leak-check passes.
# From the repository root, run these commands in order.
# 1. python3 -I docs/diagrams/flow.gen.py
# 2. python3 -I ~/.claude/skills/excalidraw-diagrams/scripts/export.py docs/flow.excalidraw --formats svg
# 3. PYTHONDONTWRITEBYTECODE=1 python3 -I docs/diagrams/clean_svg.py docs/flow.svg
# 4. scripts/leak-check docs/flow.excalidraw docs/flow.svg
import sys, os
sys.path.insert(0, os.path.expanduser('~/.claude/skills/excalidraw-diagrams/scripts'))
from exd import *
s = Scene(font='clean', teams={
    'Lead (Claude)': ('#e7f5ff', '#1971c2', 'solid'),
    'Codex': ('#fff3bf', '#e67700', 'solid'),
    'Other family': ('#f3f0ff', '#6741d9', 'solid'),
    'The user': ('#ebfbee', '#2f9e44', 'solid'),
    'Another hand': ('#fff0f6', '#a61e4d', 'solid'),
})
X = dict(rfc=0, plan=260, prev=520, ok=780, build=1040, rev=1300, pr=1560, merge=1820)
Y = 0
s.text('One change, end to end', -20, -250, 36)
s.text('A lead plans, Codex builds, the other model family reviews, the user approves and merges', -20, -200, 18, color=MUTED)
for k, h in [('rfc','RULE CHANGE?'),('plan','DRIVE'),('prev','PLAN REVIEW'),('ok','APPROVE'),('build','BUILD'),('rev','REVIEW'),('pr','DRAFT PR'),('merge','MERGE')]:
    s.text(h, X[k], -120, 14, color=MUTED)
rfc = s.step('RFC names the rule\nanother hand decides', X['rfc'], Y, team='Another hand', chip_at='right')
ref = s.box('refused: reason\nin decisions.md', X['rfc'], 170, 200, 70, size=14, style='dashed')
s.arrow([(X['rfc']+40, Y+90), (X['rfc']+40, 170)], style='dashed')
s.text('accepted:\nrule amended', X['rfc']+205, Y-42, 12, color=MUTED)
plan = s.step('brief.md +\nplan.md', X['plan'], Y, team='Lead (Claude)')
prev = s.step('plan-review.md\nfindings only', X['prev'], Y, team='Codex')
ok = s.gate('the user\napproves?', X['ok'], Y - 20, team='The user', chip_at='below-right')
build = s.step('build + tests\nred first', X['build'], Y, team='Codex')
rev = s.step('review.md\nReviewed: <sha>', X['rev'], Y, team='Other family')
pr = s.step('push + draft PR\nwhen clean for HEAD', X['pr'], Y, team='Lead (Claude)')
mg = s.step('ready + merge', X['merge'], Y, team='The user', by_hand=True)
s.arrow([right(rfc), left(plan)])
s.arrow([right(plan), left(prev)])
s.arrow([right(prev), left(ok)])
s.arrow([right(ok), left(build)])
s.arrow([right(build), left(rev)])
s.arrow([right(rev), left(pr)])
s.arrow([right(pr), left(mg)])
# bypass for small fixes
s.arrow([(X['plan']+150, Y), (X['plan']+150, Y-60), (X['ok']+100, Y-60), (X['ok']+100, Y-20)], style='dashed', color=MUTED)
s.text('small fix: skip plan review, say why', X['plan']+170, Y-90, 13, color=MUTED)
# review loop
s.arrow([(X['rev']+100, Y), (X['rev']+100, Y-60), (X['build']+100, Y-60), (X['build']+100, Y)], style='dashed')
s.text('findings back to the builder, max 2 rounds', X['build']+40, Y-90, 13)
# lessons row
LY = 340
s.band(-30, LY - 30, 2100, 150, fill='#f8f9fa')
issue = s.box('bd issue\n(or the lead\'s report)', X['merge'] - 20, LY, 240, 90)
s.text('Lessons: every stage ends its reply with 1–3 lines, or "none".\nThe lead keeps only those that would change a rule, profile, prompt or doc.', 20, LY + 10, 16)
for k in ('prev', 'build', 'rev'):
    s.arrow([(X[k]+40, Y+132), (X[k]+40, LY-30)], style='dotted', color=MUTED)
s.arrow([(1500, LY+45), (X['merge']-20, LY+45)], style='dotted', color=MUTED)
NY = 560
s.box('A finding not taken names its discharge\nsettles: bd issue, follow-up PR or the user\'s call\nlapses: a date or an event', 0, NY, 560, 100, size=15, fill='#fff9db')
s.text('APPLIES AT: APPROVE, SETTLE, ROUND LIMIT', 0, NY + 110, 13, color=MUTED)
s.box('Pushed history is append-only\nmerge the base into a pushed branch; never\nrewrite a pushed commit or force-push,\nand never tell another agent to', 640, NY, 560, 100, size=15, fill='#fff9db')
s.text('APPLIES AT: BUILD, DRAFT PR, EVERY PROMPT', 640, NY + 110, 13, color=MUTED)
s.text('Rules from meta-team (gertsylvest/meta-team): append-only history, discharge-named acceptances, inline lessons.', 0, NY + 160, 13, color=MUTED)
def rnd(v):
    if isinstance(v, float): return round(v, 2)
    if isinstance(v, list): return [rnd(i) for i in v]
    if isinstance(v, dict): return {k: rnd(i) for k, i in v.items()}
    return v
s.els[:] = [rnd(e) for e in s.els]
for e in s.els:
    e['seed'] = e['seed'] % 9999999 + 1; e['versionNonce'] = e['versionNonce'] % 9999999 + 1
s.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flow.excalidraw'))
