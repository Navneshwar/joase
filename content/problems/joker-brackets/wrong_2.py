def joker_brackets(text):
    return abs(text.count("(") - text.count(")")) <= text.count("*")
