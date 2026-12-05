"""Count the services database for the summary and its figures.

Usage (from the repo root, with the PR 29 branch checked out in a worktree):
  git worktree add /tmp/wt29 origin/claude/community-match-1796455439
  python3 summaries/services-database/make_data.py data/services/out/services.json \
      /tmp/wt29/data/services/out/services.json . /tmp/wt29 summaries/services-database/data
Writes headline, needs, counties, completeness, fit and sources JSON files ({rows, meta}).
"""
import json, sys, collections as C, importlib.util
MAIN, PR29, REPO, PR29REPO, OUT = sys.argv[1:6]
sys.path.insert(0, REPO + '/data/services')
from lib.common import WA_COUNTIES
import recommend as rec
src_text = open(__file__).read()
def needs_of(s, R):
    tags = set(s['service_tags']); pr = {p['program_id'] for p in s['programs']}
    m = {n for n in R.NEED_PROGRAMS if set(R.NEED_PROGRAMS[n]) & pr or R.NEED_TAGS.get(n, set()) & tags}
    lim = [R.TAG_NEEDS[t] for t in tags if t in R.TAG_NEEDS]
    if lim: m &= set().union(*lim)
    return m
spec = importlib.util.spec_from_file_location('rec29', PR29REPO + '/data/services/recommend.py')
sys.path.insert(0, PR29REPO + '/data/services')
for k in [k for k in sys.modules if k == 'lib' or k.startswith('lib.')]: del sys.modules[k]
R29 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R29)
d = json.load(open(MAIN)); p = json.load(open(PR29))
CC = ('dcyf_child_care', 'dcyf_eceap')
LABEL = {'childcare': 'Child care', 'pregnancy_and_parenting_support': 'Pregnancy and parenting support',
 'health_coverage': 'Health coverage help', 'child_health': 'Child health', 'food': 'Food', 'baby_supplies': 'Baby supplies',
 'safety': 'Safety (DV, sexual assault)', 'housing': 'Housing', 'money': 'Money (cash help)', 'emotional_support': 'Emotional support',
 'transportation': 'Transportation', 'disability_support': 'Disability support', 'utilities': 'Utilities',
 'time_off_work': 'Time off work', 'phone_internet': 'Phone and internet'}
def save(name, rows, desc):
    json.dump({'rows': rows, 'meta': [{'label': 'make_onesheet_data.py', 'value': src_text, 'type': 'code', 'lang': 'python'},
               {'label': 'Input', 'value': 'data/services/out/services.json on main (build 2026-12-05) and on PR 29 branch'},
               {'label': 'What', 'value': desc}]}, open(f'{OUT}/{name}.json', 'w'), indent=0)
nm = C.Counter(n for s in d for n in needs_of(s, rec)); np_ = C.Counter(n for s in p for n in needs_of(s, R29))
def gaps(data, R, n):
    return [c for c in WA_COUNTIES if not any((s['county'] == c or c in s['service_area']) and n in needs_of(s, R) for s in data)]
rows = []
for n in R29.NEED_PROGRAMS:
    g = gaps(p, R29, n); statewide_only = len(g) == 39
    rows.append({'need': LABEL.get(n, n), 'main': nm.get(n, 0), 'with_pr29': np_.get(n, 0), 'added_by_pr29': np_.get(n, 0) - nm.get(n, 0),
                 'gap_counties_pr29': 'statewide line only' if statewide_only else (', '.join(g) or 'none')})
rows.sort(key=lambda r: -r['with_pr29'])
save('needs', rows, 'Services meeting each client need (recommend.py tag and program rules); counties with no county-level service')
rows = []
for c in WA_COUNTIES:
    inc = [s for s in d if s['county'] == c or c in s['service_area']]
    cc = sum(1 for s in inc if s['source_id'] in CC)
    rows.append({'county': c, 'services': len(inc), 'child_care_preschool': cc, 'other': len(inc) - cc})
rows.sort(key=lambda r: -r['services'])
save('counties', rows, 'Services sited in or serving each county on main (statewide lines not counted)')
src = C.Counter(s['source_id'] for s in d)
save('sources', [{'source': k, 'rows': v} for k, v in src.most_common()], 'Rows per source on main')
def has(v): return v not in (None, '', [], {})
nc = [s for s in d if s['source_id'] not in CC]
def fieldcount(rows_, f):
    if f == 'hours': return sum(1 for s in rows_ if has(s.get('hours')) and s['source_id'] != 'hrsa_health_centers')
    return sum(1 for s in rows_ if has(s.get(f)))
F = [('phone', 'Phone'), ('address', 'Street address'), ('url', 'Website'), ('lat', 'Map coordinates'), ('eligibility_notes', 'Eligibility notes'),
     ('cost', 'Cost (free or sliding)'), ('eligibility_requirements', 'Eligibility rules, quoted'), ('accepts_apple_health', 'Takes Apple Health'),
     ('hours', 'Real opening hours'), ('languages', 'Language listed'), ('access_mode', 'Walk-in or appointment'), ('id_required', 'ID rules'), ('transit_access', 'Near transit')]
save('completeness', [{'field': lab, 'rows_non_childcare': fieldcount(nc, f), 'pct_non_childcare': round(100 * fieldcount(nc, f) / len(nc)),
      'rows_all': fieldcount(d, f), 'pct_all': round(100 * fieldcount(d, f) / len(d))} for f, lab in F],
     'Rows with each field filled; hours exclude HRSA hours-per-week figures')
langs = C.Counter(l for s in d for l in s['languages'])
fit = C.Counter(t for s in d for t in s['fit_tags'])
fr = [{'group': 'Fit', 'label': 'LGBTQ+ affirming', 'rows': fit['lgbtq_affirming']},
      {'group': 'Fit', 'label': 'Culturally specific', 'rows': sum(1 for s in d if s['culturally_specific_for'])},
      {'group': 'Fit', 'label': 'Faith-based', 'rows': fit['faith_based']}]
for l, n in langs.most_common():
    if l in ('English',) or l.startswith('Interpreters') or n < 16: continue
    fr.append({'group': 'Language', 'label': l, 'rows': n})
save('fit', fr, 'Rows listing each language (16 or more rows) and each identity fit tag, main')
ev = [json.loads(l) for l in open(REPO + '/data/services/evidence/characteristics.jsonl')]
cc_n = sum(1 for s in d if s['source_id'] in CC)
head = [{'total_main': len(d), 'total_pr29': len(p), 'added_by_pr29': len(p) - len(d), 'sources': len(src), 'counties_covered': sum(1 for c in WA_COUNTIES if any(s['county'] == c or c in s['service_area'] for s in d)),
         'child_care_preschool': cc_n, 'child_care_pct': round(100 * cc_n / len(d)), 'non_childcare': len(nc),
         'quoted_claims': len(ev), 'quotes_found': sum(1 for e in ev if e.get('check', {}).get('quote_found')),
         'rows_with_quote': sum(1 for s in d if s.get('evidence')), 'with_language': sum(1 for s in d if s['languages']),
         'real_hours': fieldcount(d, 'hours')}]
cnt = {c['county']: c['services'] for c in json.load(open(f'{OUT}/counties.json'))['rows']}
head[0]['king'] = cnt['King']; head[0]['yakima'] = cnt['Yakima']; head[0]['smallest'] = min(cnt.values())
head[0]['king_pct'] = round(100 * cnt['King'] / len(d))
save('headline', head, 'Headline counts')
print(json.dumps(head), json.dumps(json.load(open(f'{OUT}/needs.json'))['rows'][:3]))
