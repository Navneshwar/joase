def dispatch_code_count(codes, prefix):
    return sum(prefix in code for code in codes)
