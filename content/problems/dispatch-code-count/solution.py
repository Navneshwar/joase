def dispatch_code_count(codes, prefix):
    return sum(code.startswith(prefix) for code in codes)
