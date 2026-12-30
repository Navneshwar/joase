def notice_wordcount(notices):
    return max(notice.count(" ") for notice in notices)
