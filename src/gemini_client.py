"""Minimal Gemini REST client (standard library only).

The API key comes from an environment variable (GEMINI_API_KEY, GOOGLE_API_KEY or OPENAI_API_KEY as in the team
README) or, on macOS, from the Keychain item 'GEMINI_API_KEY'. It is never read from or written to a file, never printed.
Every call returns telemetry: wall-clock latency (time.perf_counter), token usage from the
API's usageMetadata, retries and errors, so cost/latency numbers are measured, not invented.
"""
import json, os, ssl, subprocess, sys, time, urllib.request, urllib.error

BASE = 'https://generativelanguage.googleapis.com/v1beta/models/'


def _ctx():
    try:
        import certifi  # macOS python.org builds sometimes lack root certificates
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _key():
    k = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY') or os.getenv('OPENAI_API_KEY')  # team README stores the Gemini key in OPENAI_API_KEY
    if not k and sys.platform == 'darwin':
        r = subprocess.run(['security', 'find-generic-password', '-s', 'GEMINI_API_KEY', '-w'], capture_output=True, text=True)
        k = r.stdout.strip() if r.returncode == 0 else None
        if k:
            os.environ['GEMINI_API_KEY'] = k  # this process only
    if not k:
        raise SystemExit('No Gemini key found. Set OPENAI_API_KEY (team README) or GEMINI_API_KEY in the terminal, or store it in the macOS Keychain as GEMINI_API_KEY. Never in a file.')
    return k


def _post(url, body, max_retries=3):
    data = json.dumps(body).encode()
    retries, last = 0, None
    while True:
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json', 'x-goog-api-key': _key()})
        try:
            with urllib.request.urlopen(req, timeout=120, context=_ctx()) as r:
                return json.loads(r.read().decode()), retries, None
        except urllib.error.HTTPError as e:
            last = f'HTTP {e.code}: {e.read().decode(errors="replace")[:300]}'
            if e.code in (429, 500, 502, 503, 504) and retries < max_retries:
                retries += 1; time.sleep(min(60, 10 * 2 ** (retries - 1))); continue
            return None, retries, last
        except Exception as e:  # network errors
            last = f'{type(e).__name__}: {e}'
            if retries < max_retries:
                retries += 1; time.sleep(5 * retries); continue
            return None, retries, last


def generate(prompt, system=None, model=None, temperature=0.0):
    model = model or os.getenv('GEMINI_MODEL') or os.getenv('OPENAI_MODEL') or 'gemini-3.5-flash-lite'
    body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}], 'generationConfig': {'temperature': temperature}}
    if system:
        body['systemInstruction'] = {'parts': [{'text': system}]}
    t0 = time.perf_counter()
    res, retries, err = _post(BASE + model + ':generateContent', body)
    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    out = {'model': model, 'latency_ms': latency_ms, 'retries': retries, 'error': err, 'text': None,
           'input_tokens': None, 'output_tokens': None, 'thought_tokens': None, 'usage_source': 'unavailable'}
    if res:
        try:
            out['text'] = ''.join(p.get('text', '') for p in res['candidates'][0]['content']['parts'])
        except (KeyError, IndexError):
            out['error'] = 'no text in response: ' + json.dumps(res)[:300]
        u = res.get('usageMetadata', {})
        if u:
            out.update(input_tokens=u.get('promptTokenCount'), output_tokens=u.get('candidatesTokenCount', 0),
                       thought_tokens=u.get('thoughtsTokenCount', 0), usage_source='api_usageMetadata')
        out['model_version'] = res.get('modelVersion')
    return out


def embed(texts, model=None):
    model = model or os.getenv('GEMINI_EMBED_MODEL', 'gemini-embedding-001')
    body = {'requests': [{'model': 'models/' + model, 'content': {'parts': [{'text': t}]}} for t in texts]}
    t0 = time.perf_counter()
    res, retries, err = _post(BASE + model + ':batchEmbedContents', body)
    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    if not res:
        raise RuntimeError(f'Embedding failed: {err}')
    return [e['values'] for e in res['embeddings']], {'model': model, 'latency_ms': latency_ms, 'retries': retries}
