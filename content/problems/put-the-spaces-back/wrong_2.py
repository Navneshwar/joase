def put_the_spaces_back(text, places):
    for place in places:
        text = text[:place] + " " + text[place:]
    return text
