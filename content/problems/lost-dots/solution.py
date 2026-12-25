def lost_dots(digits):
    result = []

    def split(start, parts):
        if len(parts) == 4:
            if start == len(digits):
                result.append(".".join(parts))
            return
        for end in range(start + 1, min(start + 3, len(digits)) + 1):
            part = digits[start:end]
            if (part[0] == "0" and len(part) > 1) or int(part) > 255:
                continue
            split(end, parts + [part])

    split(0, [])
    return result
