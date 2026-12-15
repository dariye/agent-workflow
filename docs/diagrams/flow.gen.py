# This generator imports the excalidraw-diagrams skill from ~/.claude/skills/, outside this repo.
# clean_svg.py drops the embedded font and rounds numbers so leak-check passes.
# From the repository root, run these commands in order.
# 1. python3 -I docs/diagrams/flow.gen.py
# 2. python3 -I ~/.claude/skills/excalidraw-diagrams/scripts/export.py docs/flow.excalidraw --formats svg
# 3. PYTHONDONTWRITEBYTECODE=1 python3 -I docs/diagrams/clean_svg.py docs/flow.svg
# 4. scripts/leak-check docs/flow.excalidraw docs/flow.svg
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.expanduser('~/.claude/skills/excalidraw-diagrams/scripts'))
from exd import MUTED, Scene, left, right, top

palette = {
    'lead': ('#e7f5ff', '#1864ab', 'solid'),
    'plan check': ('#e6fcf5', '#087f5b', 'solid'),
    'builder': ('#fff3bf', '#995400', 'solid'),
    'reviewer': ('#f3f0ff', '#6741d9', 'solid'),
    'person': ('#ebfbee', '#2b6b32', 'solid'),
    'idea': ('#f8f9fa', '#495057', 'solid'),
}

scene = Scene(font='clean', teams=palette, roughness=0)
scene.text('One change, end to end', 0, 0, 32)

width = 164
height = 78
row_y = 150
stages = [
    ('Idea', 'idea', None),
    ('Plan\nLead agent', 'lead', 'Claude'),
    ('Check the plan\nWhen needed', 'plan check', 'Codex'),
    ('Approve the plan', 'person', 'You'),
    ('Build\nTests first', 'builder', 'Codex'),
    ('Review\nDifferent family', 'reviewer', 'Claude'),
    ('Open a draft PR', 'lead', 'Claude'),
    ('Merge', 'person', 'You'),
]
boxes = []
for index, (label, role, chip) in enumerate(stages):
    # Leave extra room for the optional decision branch between Idea and Plan.
    x = index * 202 + (30 if index else 0)
    fill, stroke, _ = palette[role]
    box = scene.box(label, x, row_y, width, height, size=17, fill=fill, color=stroke)
    boxes.append(box)
    if chip:
        scene.chip(chip, x + width / 2, row_y + height + 12, role, w=88)

for source, target in zip(boxes, boxes[1:]):
    scene.arrow([right(source), left(target)], color=MUTED)

# A rule change needs a separate decision before planning the build.
idea, plan = boxes[:2]
idea_x, _ = top(idea)
plan_x, _ = top(plan)
decision = scene.box('Changing a rule?\nDecide first', 114, 60, 168, 54,
                     size=15, color=MUTED, fill='#f8f9fa', style='dashed')
decision_y = left(decision)[1]
scene.arrow([top(idea), (idea_x, decision_y), left(decision)], style='dashed', color=MUTED)
scene.arrow([right(decision), (plan_x, decision_y), top(plan)], style='dashed', color=MUTED)

builder, reviewer = boxes[4:6]
build_x, _ = top(builder)
review_x, _ = top(reviewer)
scene.arrow([top(reviewer), (review_x, 117), (build_x, 117), top(builder)],
            style='dashed', color=palette['reviewer'][1])
scene.text('Fix review findings\nUp to two rounds', build_x + 28, 62, 15,
           color=palette['reviewer'][1])

scene.text('A person approves and merges today. These steps could be automated later.',
           525, 285, 15, color=palette['person'][1])


def rounded_values(value):
    if isinstance(value, float):
        return round(value, 2)
    if isinstance(value, list):
        return [rounded_values(item) for item in value]
    if isinstance(value, dict):
        return {key: rounded_values(item) for key, item in value.items()}
    return value


# Keep generated values within the public repo's leak-check limits.
scene.els[:] = [rounded_values(element) for element in scene.els]
for element in scene.els:
    for key in ('seed', 'versionNonce'):
        element[key] = element[key] % 9999999 + 1
scene.save(Path(__file__).resolve().parents[1] / 'flow.excalidraw')
