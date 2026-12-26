def mirror_strip_cuts(strip):
    pieces = list(range(len(strip)+1))
    for center in range(len(strip)):
        for right in (center,center+1):
            left = center
            while left >= 0 and right < len(strip) and strip[left] == strip[right]:
                pieces[right+1] = min(pieces[right+1],pieces[left]+1)
                left -= 1
                right += 1
    return max(0,pieces[-1]-1)
