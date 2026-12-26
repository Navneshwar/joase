def biggest_house_number(plates):
    def compare(a, b):
        # Try both orders of two plates and take the better one.
        return -1 if a + b > b + a else 1 if a + b < b + a else 0

    texts = sorted(map(str, plates), reverse=True)
    return "0" if texts[0] == "0" else "".join(texts)
