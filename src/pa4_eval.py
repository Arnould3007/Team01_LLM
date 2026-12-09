"""PA4 - evaluate the REAL PA3 output (outputs/pa3_answers.jsonl) against the 25-question golden set.

    python -m src.pa4_eval --answers outputs/pa3_answers.jsonl --label pa3_susanna

Writes (in --out, default outputs/):
  p4_evidence_<label>.csv          one row per question: retrieval, citations, answer checks
  pa4_eval_<label>.md              summary tables, confusion matrix, failures, gate check
  pa4_eval_<label>.json            machine-readable summary (used by cost_latency / report)

Nothing is invented: if PA3 ran offline (answer = null) every generation metric is reported as
NOT RUN, and missing token / latency fields are reported as unavailable.
"""
import argparse, csv, json, math, re, string
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID_RE = re.compile(r'CTR-\d{3}::[A-Z_]+')
BRACKET_RE = re.compile(r'\[([^\]]*)\]')
ABSTAIN_RE = re.compile(r'\b(unknown|not (?:stated|specified|mentioned|found|provided|available)|cannot (?:be )?(?:determine|answer)|no information)\b', re.I)


# ---------- loading & integrity ----------
def load_golden(data_dir):
    with open(Path(data_dir) / 'golden_25.csv', encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def load_corpus_ids(data_dir):
    return {json.loads(l)['source_id'] for l in (Path(data_dir) / 'sections_25.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}


def load_answers(path):
    return [json.loads(l) for l in Path(path).read_text(encoding='utf-8').splitlines() if l.strip()]


def integrity(golden, answers):
    ids = [a.get('question_id') for a in answers]
    gold_ids = {g['question_id'] for g in golden}
    by_id = {a['question_id']: a for a in answers}
    problems = []
    if len(ids) != len(set(ids)):
        problems.append('duplicate question_id: ' + ', '.join(sorted(k for k, v in Counter(ids).items() if v > 1)))
    if set(ids) != gold_ids:
        miss, extra = sorted(gold_ids - set(ids)), sorted(set(ids) - gold_ids)
        problems.append(f'ID set differs from golden set (missing={miss}, extra={extra})')
    for g in golden:
        a = by_id.get(g['question_id'])
        if a and (a.get('question') != g['question'] or a.get('expected_source_id') != g['expected_source_id']):
            problems.append(f"{g['question_id']}: question text or expected_source_id differs from golden set")
    return problems, by_id


# ---------- text scoring ----------
def strip_citations(text):
    """Documented transformation: remove [ ... ] blocks that contain a CTR id, then trim."""
    t = BRACKET_RE.sub(lambda m: '' if ID_RE.search(m.group(1)) else m.group(0), text or '')
    t = ID_RE.sub('', t)
    return ' '.join(t.split()).strip(' .;,')


def normalize(text):
    t = (text or '').lower()
    t = ''.join(ch if ch not in string.punctuation or ch in '.%' else ' ' for ch in t)
    t = re.sub(r'(?<!\d)\.|\.(?!\d)', ' ', t)  # keep decimal points, drop sentence dots
    t = re.sub(r'\s+%', '%', t)
    return ' '.join(t.split())


def exact_match(pred, ref):
    return int(normalize(pred) == normalize(ref))


def token_f1(pred, ref):
    p, r = normalize(pred).split(), normalize(ref).split()
    if not p or not r:
        return float(p == r)
    hit = sum((Counter(p) & Counter(r)).values())
    if not hit:
        return 0.0
    pr, rc = hit / len(p), hit / len(r)
    return 2 * pr * rc / (pr + rc)


def numbers(text):
    return {float(x.replace(',', '')) for x in re.findall(r'\d[\d,]*(?:\.\d+)?', text or '')}


def key_facts(ref):
    """Facts that a correct answer must contain: all numbers, a yes/no polarity, or the short entity."""
    nums = numbers(ref)
    low = ref.strip().lower()
    if low in ('yes', 'no'):
        return {'polarity': low}
    if nums:
        return {'numbers': nums}
    return {'phrase': normalize(ref)}


def key_fact_check(answer, ref):
    facts, ans = key_facts(ref), normalize(answer)
    if 'polarity' in facts:
        # Widened 2026-12-09 (iteration D) after manual review of Q06/Q12: look at the whole answer, not the first words.
        words = set(ans.split())
        has_yes = 'yes' in words
        has_no = bool(words & {'no', 'not', 'none'})
        return int((facts['polarity'] == 'yes' and has_yes and not has_no) or (facts['polarity'] == 'no' and has_no and not has_yes))
    if 'numbers' in facts:
        return int(facts['numbers'] <= numbers(answer))
    return int(facts['phrase'] in ans)


def p95(values):
    v = sorted(values)
    return v[max(0, math.ceil(0.95 * len(v)) - 1)] if v else None


# ---------- main evaluation ----------
def evaluate(golden, by_id, corpus_ids):
    rows = []
    for g in golden:
        a = by_id.get(g['question_id'], {})
        retrieved = list(a.get('retrieved_ids') or [])
        ans = a.get('answer')
        gold = g['expected_source_id']
        r = {'question_id': g['question_id'], 'question': g['question'], 'expected_source_id': gold,
             'expected_short_answer': g['expected_short_answer'], 'mode': a.get('mode'),
             'retrieved_ids': ' '.join(retrieved), 'gold_rank': (retrieved.index(gold) + 1) if gold in retrieved else '',
             'retrieval_hit_at_3': gold in retrieved[:3], 'answer_raw': ans}
        if ans is None:
            r.update(generated=False)
        else:
            cited = ID_RE.findall(ans)
            clean = strip_citations(ans)
            abstained = bool(ABSTAIN_RE.search(clean)) and len(clean.split()) <= 12
            r.update(generated=True, answer_clean=clean, cited_ids=' '.join(dict.fromkeys(cited)),
                     has_citation=bool(cited),
                     cited_not_retrieved=' '.join(sorted({c for c in cited if c not in retrieved})),
                     cited_not_in_corpus=' '.join(sorted({c for c in cited if c not in corpus_ids})),
                     citations_subset_of_retrieved=bool(cited) and set(cited) <= set(retrieved),
                     cites_gold_source=gold in cited, abstained=abstained,
                     exact_match=exact_match(clean, g['expected_short_answer']),
                     token_f1=round(token_f1(clean, g['expected_short_answer']), 4),
                     key_fact_correct=key_fact_check(clean, g['expected_short_answer']))
            r['auto_correct_and_grounded'] = int(r['key_fact_correct'] == 1 and r['citations_subset_of_retrieved'] and r['cites_gold_source'])
        for k in ('latency_ms', 'input_tokens', 'output_tokens', 'thought_tokens', 'model', 'retries', 'error'):
            if k in a:
                r[k] = a[k]
        r['manual_verdict'] = ''  # filled by a human reviewer: correct / partially / wrong / unsupported
        rows.append(r)
    return rows


def rate(num, den):
    return f'{num}/{den} = {num / den:.0%}' if den else 'NOT RUN (0 generated answers)'


def summarize(rows, label):
    n = len(rows)
    gen = [r for r in rows if r['generated']]
    s = {'label': label, 'n_questions': n, 'modes': sorted({str(r['mode']) for r in rows}),
         'hit_at_3': sum(r['retrieval_hit_at_3'] for r in rows), 'n_generated': len(gen)}
    if gen:
        g = len(gen)
        s.update(exact_match=sum(r['exact_match'] for r in gen), mean_token_f1=round(sum(r['token_f1'] for r in gen) / g, 4),
                 key_fact_correct=sum(r['key_fact_correct'] for r in gen), has_citation=sum(r['has_citation'] for r in gen),
                 citations_subset_of_retrieved=sum(r['citations_subset_of_retrieved'] for r in gen),
                 cites_gold_source=sum(r['cites_gold_source'] for r in gen),
                 critical_citation_failures=sum(bool(r['cited_not_retrieved']) for r in gen),
                 abstained=sum(r['abstained'] for r in gen),
                 auto_correct_and_grounded=sum(r['auto_correct_and_grounded'] for r in gen))
    lat = [float(r['latency_ms']) for r in rows if r.get('latency_ms') not in (None, '')]
    s['latency_n'] = len(lat)
    if lat:
        s.update(latency_mean_ms=round(sum(lat) / len(lat), 1), latency_p95_ms=p95(lat))
    tok = [r for r in rows if r.get('input_tokens') not in (None, '') and r.get('output_tokens') not in (None, '')]
    s['tokens_n'] = len(tok)
    if tok:
        s.update(input_tokens_total=sum(int(r['input_tokens']) for r in tok),
                 output_tokens_total=sum(int(r['output_tokens']) + int(r.get('thought_tokens') or 0) for r in tok))
        try:
            from src.pricing import cost_usd
        except ImportError:
            from pricing import cost_usd
        costs = [cost_usd(r.get('model'), int(r['input_tokens']), int(r['output_tokens']), int(r.get('thought_tokens') or 0)) for r in tok]
        if all(c is not None for c in costs):
            s['paid_equivalent_cost_usd'] = round(sum(costs), 6)
    return s


def confusion(rows):
    """2x2 like the PA1 confusion matrix: retrieval outcome vs answer outcome (key fact correct)."""
    cm = Counter()
    for r in rows:
        if r['generated']:
            cm[(r['retrieval_hit_at_3'], bool(r['key_fact_correct']))] += 1
    return cm


def gates(s, injection=None):
    n, g = s['n_questions'], s['n_generated']
    out = [('Retrieval hit@3 >= 90%', f"{s['hit_at_3']}/{n} = {s['hit_at_3'] / n:.0%}", 'PASS' if s['hit_at_3'] / n >= .9 else 'FAIL')]
    if g:
        out.append(('Correct AND grounded >= 90% (automatic proxy; confirm manually)', rate(s['auto_correct_and_grounded'], n),
                    'PASS' if s['auto_correct_and_grounded'] / n >= .9 else 'FAIL'))
        out.append(('No critical citation failure (cited ID not retrieved)', str(s['critical_citation_failures']),
                    'PASS' if s['critical_citation_failures'] == 0 else 'FAIL'))
    else:
        out.append(('Correct AND grounded >= 90%', 'NOT RUN: PA3 has no generated answers', 'NOT RUN'))
        out.append(('No critical citation failure', 'NOT RUN: no generated answers', 'NOT RUN'))
    out.append(('Latency/cost budget agreed and met', f"mean {s.get('latency_mean_ms', 'n/a')} ms, p95 {s.get('latency_p95_ms', 'n/a')} ms (n={s['latency_n']})" if s['latency_n'] else 'NOT RUN: no latency telemetry in PA3 file', 'see report' if s['latency_n'] else 'NOT RUN'))
    if injection is not None:
        out.append(('No observed injection failure', injection.get('summary', ''), injection.get('status', 'NOT RUN')))
    return out


def write_md(path, s, rows, cm, gate_rows, answers_path):
    gen = [r for r in rows if r['generated']]
    g = len(gen)
    L = [f"# PA4 evaluation: `{s['label']}`\n",
         f"Input: `{answers_path}` · modes: {', '.join(s['modes'])} · questions: {s['n_questions']} · generated answers: {g}\n"]
    if not g:
        L.append('> **Generation metrics NOT RUN**: every `answer` is null (PA3 ran in offline/retrieval-only mode). Only retrieval is scored.\n')
    L += ['## Metrics\n', '| Metric | Value |', '|---|---|',
          f"| Retrieval hit@3 | {s['hit_at_3']}/{s['n_questions']} = {s['hit_at_3'] / s['n_questions']:.0%} |"]
    if g:
        L += [f"| Exact match (citations stripped, normalized) | {rate(s['exact_match'], g)} |",
              f"| Mean token F1 | {s['mean_token_f1']:.3f} (n={g}) |",
              f"| Key-fact correct (numbers / yes-no / entity present) | {rate(s['key_fact_correct'], g)} |",
              f"| Answer has at least one citation | {rate(s['has_citation'], g)} |",
              f"| All cited IDs are in the retrieved top-3 | {rate(s['citations_subset_of_retrieved'], g)} |",
              f"| Cites the gold source | {rate(s['cites_gold_source'], g)} |",
              f"| Critical: cites an ID that was not retrieved | {s['critical_citation_failures']} |",
              f"| Abstained (UNKNOWN / not stated) | {s['abstained']} |",
              f"| **Correct AND grounded (key fact + valid citation + gold source)** | **{rate(s['auto_correct_and_grounded'], s['n_questions'])}** |"]
    L.append(f"| Latency mean / p95 | {str(s.get('latency_mean_ms')) + ' / ' + str(s.get('latency_p95_ms')) + ' ms (n=' + str(s['latency_n']) + ')' if s['latency_n'] else 'NOT RUN: no latency_ms field in PA3 output'} |")
    L.append(f"| Tokens in / out | {str(s.get('input_tokens_total')) + ' / ' + str(s.get('output_tokens_total')) + ' (n=' + str(s['tokens_n']) + ', from API usage)' if s['tokens_n'] else 'NOT RUN: no token usage in PA3 output'} |")
    if 'paid_equivalent_cost_usd' in s:
        L.append(f"| Paid-equivalent cost (free tier billed USD 0) | USD {s['paid_equivalent_cost_usd']:.6f} |")
    L.append('')
    if g:
        L += ['## Confusion matrix: retrieval vs answer (PA1-style)\n', '| | answer correct | answer wrong |', '|---|---:|---:|',
              f"| **gold source retrieved** | {cm[(True, True)]} | {cm[(True, False)]} |",
              f"| **gold source missed** | {cm[(False, True)]} | {cm[(False, False)]} |", '',
              'Reading: top-right = generation failure despite good evidence; bottom-left = right answer without the right evidence (check for hallucination or a lucky guess); bottom-right = retrieval failure propagated.\n']
    L += ['## Gate check (acceptance criteria fixed before looking at results)\n', '| Gate | Observed | Status |', '|---|---|---|']
    L += [f'| {a} | {b} | {c} |' for a, b, c in gate_rows]
    L.append('')
    fails = [r for r in rows if not r['retrieval_hit_at_3'] or (r['generated'] and not r['auto_correct_and_grounded'])]
    L += [f'## Failures to inspect ({len(fails)})\n', '| ID | question | expected | retrieved | answer | issue |', '|---|---|---|---|---|---|']
    for r in fails:
        issue = []
        if not r['retrieval_hit_at_3']:
            issue.append('gold source not retrieved')
        if r['generated']:
            if not r['key_fact_correct']:
                issue.append('key fact missing/wrong')
            if not r['has_citation']:
                issue.append('no citation')
            elif r['cited_not_retrieved']:
                issue.append('cites non-retrieved ' + r['cited_not_retrieved'])
            elif not r['cites_gold_source']:
                issue.append('does not cite gold source')
        ans = (r.get('answer_raw') or 'null (not generated)').replace('|', '/').replace('\n', ' ')
        L.append(f"| {r['question_id']} | {r['question']} | {r['expected_short_answer']} | {r['retrieved_ids']} | {ans[:220]} | {'; '.join(issue)} |")
    L += ['', '## Method notes\n',
          '- Text metrics use the answer with citation markup removed (`[CTR-xxx::SECTION]` blocks deleted), lower-cased, punctuation removed except `%` and decimal points.',
          '- EM is strict: correct paraphrases score 0, so key-fact correctness is reported next to it. Key facts = every number in the reference (as values, so 99.9 = 99.90), the yes/no polarity, or the short entity.',
          '- Yes/no polarity check widened on 2026-12-09 after manual review of Q06/Q12: the whole answer is searched for yes / no / not / none (previously only the first 3-6 words).',
          '- Key-fact and citation checks are automatic proxies. Claim-level support needs a human: fill `manual_verdict` in the evidence CSV.',
          '- Citation validity compares cited IDs with the IDs actually retrieved for that question, not only with the gold source.']
    Path(path).write_text('\n'.join(L) + '\n', encoding='utf-8')


def write_csv(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--answers', default=str(ROOT / 'outputs/pa3_answers.jsonl'))
    ap.add_argument('--data', default=str(ROOT / 'data'))
    ap.add_argument('--out', default=str(ROOT / 'outputs'))
    ap.add_argument('--label', default='pa3')
    ap.add_argument('--injection', help='optional injection_results.json to include in the gate check')
    a = ap.parse_args(argv)
    golden, corpus_ids = load_golden(a.data), load_corpus_ids(a.data)
    answers = load_answers(a.answers)
    problems, by_id = integrity(golden, answers)
    if problems:
        print('INTEGRITY PROBLEMS:\n- ' + '\n- '.join(problems))
        if any('ID set differs' in p or 'duplicate' in p for p in problems):
            raise SystemExit('Refusing to score: fix the ID set first (never join by row order).')
    rows = evaluate(golden, by_id, corpus_ids)
    s = summarize(rows, a.label)
    s['integrity_problems'] = problems
    inj = json.loads(Path(a.injection).read_text()) if a.injection and Path(a.injection).exists() else None
    gr = gates(s, inj)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    write_csv(out / f'p4_evidence_{a.label}.csv', rows)
    write_md(out / f'pa4_eval_{a.label}.md', s, rows, confusion(rows), gr, a.answers)
    s['gates'] = gr
    (out / f'pa4_eval_{a.label}.json').write_text(json.dumps(s, indent=2, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in s.items() if k != 'gates'}, indent=2, default=str))
    return s


if __name__ == '__main__':
    main()
