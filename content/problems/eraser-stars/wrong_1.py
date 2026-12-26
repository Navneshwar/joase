def eraser_stars(text):
    return re.sub(r"[a-z]\*", "", text).replace("*", "")
