"""Process Re-imagined: browser-side PyScript LLM adapter.

This file runs in the user's browser under PyScript/Pyodide, NOT on a server.
It calls a user-specified CORS-enabled OpenAI-compatible chat-completions URL.

IMPORTANT: Browser-side API keys are exposed to the user and browser extensions.
Use a disposable, restricted key only. Do not use production credentials or
confidential process data. The endpoint MUST explicitly allow browser CORS.
Many providers (including standard OpenAI endpoints) may reject direct browser
requests; PyScript cannot bypass CORS or keep an API key secret.
"""

import json
from pyodide.http import pyfetch

PROMPT = """You are a senior insurance AP process designer. Given the current
as-is activities and roles, propose exactly five future-state activities in this
order: AI invoice intake/validation, AI matching/coding/risk, controlled posting
and reconciliation, AI exception triage, human exception approval and payment
release. Respect segregation of duties and existing ERP controls. The fifth
activity is human-only: AI task description exactly N/A, pct 0. Return ONLY
JSON: {"activities": [{"name": string, "type": one of Research/Drafting/
Data extraction/Review/Approvals/Other, "role": integer index in roles,
"minutes": nonnegative number, "pct": 0..100 number, "aiDescription": string,
"humanDescription": string}]}.
Names/descriptions must be tailored to input. Do not claim autonomous payment
approval. Times and reductions are unverified illustrative estimates."""

EDGES = [[2], [3, 4], [], [5, 3], [3]]
DEFAULT_COSTS = [(150, 5000, 35000), (135, 5000, 35000),
                 (112, 5000, 35000), (100, 5000, 41000), (0, 0, 0)]
TYPES = {'Research', 'Drafting', 'Data extraction', 'Review', 'Approvals', 'Other'}


def normalize_result(text, role_count):
    """Validate untrusted LLM output and preserve Tab 3 graph contract."""
    data = json.loads(text)
    items = data.get('activities')
    if not isinstance(items, list) or len(items) != 5:
        raise ValueError('The model must return exactly five activities.')
    output = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError('Invalid activity object.')
        name, typ = item.get('name'), item.get('type')
        role, minutes, pct = item.get('role'), item.get('minutes'), item.get('pct')
        ai, human = item.get('aiDescription'), item.get('humanDescription')
        if not isinstance(name, str) or not 0 < len(name.strip()) <= 160:
            raise ValueError('Invalid activity name.')
        if typ not in TYPES or type(role) is not int or not 0 <= role < role_count:
            raise ValueError('Invalid activity type or role.')
        if type(minutes) not in (float, int) or not 0 <= minutes <= 10000:
            raise ValueError('Invalid activity time.')
        if type(pct) not in (float, int) or not 0 <= pct <= 100:
            raise ValueError('Invalid AI time reduction.')
        if any(not isinstance(t, str) or not 0 < len(t.strip()) <= 1000 for t in (ai, human)):
            raise ValueError('Missing task descriptions.')
        if i == 4:
            ai, pct, typ = 'N/A', 0, 'Approvals'
        elif ai.strip().upper() == 'N/A':
            raise ValueError('AI-enabled activity lacks an AI description.')
        output.append(dict(id=i+1, name=name.strip(), type=typ, role=role,
                           minutes=minutes, pct=pct, next=EDGES[i],
                           aiDescription=ai.strip(), humanDescription=human.strip(),
                           changed=True))
    return output


async def generate_process(payload):
    """Called by JS via `window.runPyScriptProcess(payload)`.

    The endpoint and ephemeral key come from browser UI. We deliberately do not
    persist them. No key is placed in the HTML source or JSON exports.
    """
    endpoint = payload.get('endpoint', '').strip()
    key = payload.get('key', '').strip()
    model = payload.get('model', '').strip()
    if not endpoint.startswith('https://') or not endpoint.endswith('/chat/completions'):
        raise ValueError('Provide an HTTPS CORS-enabled /chat/completions endpoint.')
    if not key or not model:
        raise ValueError('Enter an API key and model name in the browser.')
    roles = payload.get('roles', [])
    activities = payload.get('activities', [])
    if not 1 <= len(roles) <= 50 or not 1 <= len(activities) <= 200:
        raise ValueError('Invalid number of roles or activities.')
    # Whitelist inputs; salaries and business-case data are never sent.
    context = dict(process=str(payload.get('process', ''))[:150],
                   roles=[str(r.get('name', ''))[:100] for r in roles],
                   activities=[dict(id=a.get('id'), name=str(a.get('name',''))[:180],
                                    type=a.get('type'), role=a.get('role'),
                                    minutes=a.get('minutes'), next=a.get('next', []))
                               for a in activities])
    body = {'model': model, 'messages': [
        {'role': 'system', 'content': PROMPT},
        {'role': 'user', 'content': json.dumps(context)}],
        'response_format': {'type': 'json_object'}}
    try:
        response = await pyfetch(endpoint, method='POST',
                                 headers={'Authorization': 'Bearer ' + key,
                                          'Content-Type': 'application/json'},
                                 body=json.dumps(body))
    except Exception as exc:
        raise RuntimeError('Browser request blocked or network unavailable. '
                           'Check CORS policy and endpoint compatibility.') from exc
    if not response.ok:
        raise RuntimeError(f'Model endpoint returned HTTP {response.status}.')
    result = await response.json()
    try:
        content = result['choices'][0]['message']['content']
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError('Unexpected model response format.') from exc
    return {'activities': normalize_result(content, len(roles)), 'model': model}


# PyScript's JS interop: wrap async Python function in a promise-returning proxy.
from js import window
from pyodide.ffi import create_proxy, to_js

async def _bridge(payload):
    # payload is a JsProxy. Convert to plain Python objects for validation.
    request = payload.to_py()
    result = await generate_process(request)
    return to_js(result, dict_converter=window.Object.fromEntries)

window.runPyScriptProcess = create_proxy(_bridge)
window.processPyScriptReady = True
