def completion_rate(completed, total):
    return round((completed / total) * 100, 2) if total > 0 else 0
