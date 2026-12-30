def notice_wordcount(notices):
    return max(notice.count(" ") + 1 for notice in notices)
