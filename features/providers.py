"""Provider configuration for novel generation APIs.

Single source of truth for supported providers, their base URLs,
and available models. Used by both the web routes (to serve
/api/providers) and by tasks.py (to derive base_url and strong_model).
"""

# Each provider entry:
#   label     – human-readable name shown in the UI
#   base_url  – OpenAI-compatible API base URL
#   models    – list of {group, value, label} dicts, ordered strongest first
PROVIDER_CONFIG = {
    'openai': {
        'label': 'OpenAI',
        'base_url': 'https://api.openai.com/v1',
        'models': [
            {'group': 'Larger models', 'value': 'gpt-5.4',      'label': 'gpt-5.4'},
            {'group': 'Larger models', 'value': 'gpt-5',        'label': 'gpt-5'},
            {'group': 'Larger models', 'value': 'gpt-4.1',      'label': 'gpt-4.1'},
            {'group': 'Smaller models', 'value': 'gpt-5.4-mini',  'label': 'gpt-5.4-mini'},
            {'group': 'Smaller models', 'value': 'gpt-5.4-nano',  'label': 'gpt-5.4-nano'},
            {'group': 'Smaller models', 'value': 'gpt-5-mini',    'label': 'gpt-5-mini'},
            {'group': 'Smaller models', 'value': 'gpt-4.1-mini',  'label': 'gpt-4.1-mini'},
        ],
    },
    'xai': {
        'label': 'xAI / Grok',
        'base_url': 'https://api.x.ai/v1',
        'models': [
            {'group': 'Larger models', 'value': 'grok-3',          'label': 'grok-3'},
            {'group': 'Larger models', 'value': 'grok-3-fast',     'label': 'grok-3-fast'},
            {'group': 'Smaller models', 'value': 'grok-3-mini',     'label': 'grok-3-mini'},
            {'group': 'Smaller models', 'value': 'grok-3-mini-fast', 'label': 'grok-3-mini-fast'},
        ],
    },
}

DEFAULT_PROVIDER = 'openai'
DEFAULT_BASE_URL = PROVIDER_CONFIG[DEFAULT_PROVIDER]['base_url']


def get_base_url(provider: str) -> str:
    """Return the base URL for a provider name, defaulting to OpenAI."""
    return PROVIDER_CONFIG.get(provider, PROVIDER_CONFIG[DEFAULT_PROVIDER])['base_url']


def get_strong_model(provider: str) -> str:
    """Return the strongest (first) model for a provider."""
    models = PROVIDER_CONFIG.get(provider, PROVIDER_CONFIG[DEFAULT_PROVIDER])['models']
    return models[0]['value']
