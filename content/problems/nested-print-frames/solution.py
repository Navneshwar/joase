def nested_print_frames(frames):
    tails = []
    for width,height in sorted(frames,key=lambda f:(f[0],-f[1])):
        i = bisect.bisect_left(tails,height)
        if i == len(tails):
            tails.append(height)
        else:
            tails[i] = height
    return len(tails)
