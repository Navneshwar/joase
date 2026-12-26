def mirror_stamps(strip):
    count = 0
    for center in range(0, 2*len(strip)-1, 2):
        left, right = center//2, (center+1)//2
        while left >= 0 and right < len(strip) and strip[left] == strip[right]:
            count += 1
            left -= 1
            right += 1
    return count
