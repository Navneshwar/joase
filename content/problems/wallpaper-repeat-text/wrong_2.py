def wallpaper_repeat_text(strip, wish):
    # So many strips are at least as long as the wish.
    count = max(1, len(wish) // len(strip))
    if wish in strip * count:
        return count
    # One more is needed if the wish starts in the middle of a strip.
    if wish in strip * (count + 1):
        return count + 1
    return -1
