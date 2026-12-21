"""Apply the skip/reschedule fixes to a grocy-chores-card.js (source or the rollup bundle)."""
import re, sys
p = sys.argv[1]; t = open(p).read(); o = t
for fn in ('_skipToNextDay', '_doReschedule'):
    head = f"    async {fn}() {{\n        if (!this._rescheduleItem) {{\n            return;\n        }}\n"
    if head in t and f"{fn}() {{\n        if (!this._rescheduleItem) {{\n            return;\n        }}\n        // Keep" not in t:
        t = t.replace(head, head + "        // Keep a reference: _closeRescheduleDialog() clears this._rescheduleItem\n"
                      "        const item = this._rescheduleItem;\n"
                      "        const itemLabel = item.__type === \"chore\" ? \"Chore\" : \"Task\";\n", 1)
t = t.replace('const itemType = this._rescheduleItem.__type === "chore" ? "Chore" : "Task";\n', 'const itemType = itemLabel;\n')
t = t.replace('const itemType = this._rescheduleItem.__type === "chore" ? "chore" : "task";\n', 'const itemType = itemLabel.toLowerCase();\n')
t = t.replace('const grocyEntity = this.entities.find(e => e.attributes.chores || e.attributes.tasks);',
              'const grocyEntity = this.entities.find(e => e.attributes.chores);')
s = t.index('async _skipToNextDay()'); e = t.index('_shouldShowAssignToMe() {')
seg = t[s:e]
seg = re.sub(r'this\._rescheduleItem\.(?!.*= null)', 'item.', seg)
t = t[:s] + seg + t[e:]
t = t.replace('''                            raised
                            style="width: 100%;">
                            <ha-icon icon="mdi:skip-next-circle-outline" style="margin-right: 8px;"></ha-icon>''',
              '''                            appearance="filled"
                            style="width: 100%;">
                            <ha-icon slot="start" icon="mdi:skip-next-circle-outline"></ha-icon>''')
t = re.sub(r'\n(\s+)raised>', r'\n\1appearance="accent">', t)
t = re.sub(r'\n(\s+)outlined>', r'\n\1appearance="plain">', t)
open(p, 'w').write(t)
print(p, 'changed' if t != o else 'unchanged', '| raised/outlined left', len(re.findall(r'\n\s+(raised|outlined)\s*\n?>', t)),
      '| item refs after close OK:', 'itemLabel' in t)
