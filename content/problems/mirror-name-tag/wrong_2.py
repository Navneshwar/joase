def mirror_name_tag(tags):
    for tag in tags:
        left, right = 0, len(tag) - 1
        while left < right and tag[left] == tag[right]:
            left += 1
            right -= 1
        if left >= right:
            return tag
    return tags[0]
