
# Store previously generated answers
response_cache = {}


def get_cached_response(message):
    return response_cache.get(message)


def save_response(message, answer):
    response_cache[message] = answer
