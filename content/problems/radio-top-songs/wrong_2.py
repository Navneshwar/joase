def radio_top_songs(plays, k):
    count = {}
    chart = []
    charts = []
    for song in plays:
        count[song] = count.get(song, 0) + 1
        if song not in chart:
            chart.append(song)
        # Only this song's count changed, so it can only move up.
        i = chart.index(song)
        while i > 0 and (-count[song], song) < (-count[chart[i - 1]], chart[i - 1]):
            chart[i] = chart[i - 1]
            i -= 1
        chart[i] = song
        if len(chart) >= k:
            chart.pop()
        charts.append(chart[:])
    return charts
