def engraver_key_bands(names):
    band = {}
    for index, keys in enumerate(('qwertyuiop', 'asdfghjkl', 'zxcvbnm')):
        for key in keys:
            band[key] = index
    result = []
    for name in names:
        first = band[name[0].lower()]
        if all(band[key.lower()] == first for key in name):
            result.append(name.lower())
    return result
