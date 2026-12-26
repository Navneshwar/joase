def song_of_vowels(song, k):
    now = sum(letter in "aeiou" for letter in song[:k])
    best = now
    for i in range(k, len(song)):
        now += (song[i] in "aeiou") - (song[i - k] in "aeiou")
        best = max(best, now)
    return best
