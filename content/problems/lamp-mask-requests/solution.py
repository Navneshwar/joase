def lamp_mask_requests(masks, requests):
    prefix = [0]
    for mask in masks:
        prefix.append(prefix[-1] ^ mask)
    # Toggling the earlier prefix again cancels it out.
    return [prefix[right + 1] ^ prefix[left] for left, right in requests]
