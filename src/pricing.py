"""Paid-tier list prices used for a *paid-equivalent* cost estimate.

The team runs on the Gemini FREE tier, so the actual amount billed is USD 0.
Source: https://ai.google.dev/gemini-api/docs/pricing (checked 2026-12-09; re-check on the run day).
Units: USD per 1,000,000 tokens, text, standard (non-batch). Thinking tokens are billed as output.
"""
PRICING_URL = 'https://ai.google.dev/gemini-api/docs/pricing'
PRICING_CHECKED = '2026-12-09'
# gemini-3.5-flash-lite (team model): no price on the pricing page when checked -> cost reported as unavailable.
PRICES = {
    'gemini-3.5-flash': (1.50, 9.00),
    'gemini-3.1-flash-lite': (0.25, 1.50),
    'gemini-3-flash-preview': (0.50, 3.00),
    'gemini-2.5-pro': (1.25, 10.00),
    'gemini-2.5-flash': (0.30, 2.50),
    'gemini-2.5-flash-lite': (0.10, 0.40),
}
EMBED_PRICES = {'gemini-embedding-001': 0.15, 'gemini-embedding-2': 0.20}


def price_for(model):
    model = (model or '').replace('models/', '')
    return PRICES.get(model)  # exact id only: 'gemini-3.5-flash-lite' must not get 'gemini-3.5-flash' prices


def cost_usd(model, input_tokens, output_tokens, thought_tokens=0):
    p = price_for(model)
    if p is None or input_tokens is None or output_tokens is None:
        return None
    return (input_tokens * p[0] + ((output_tokens or 0) + (thought_tokens or 0)) * p[1]) / 1_000_000
