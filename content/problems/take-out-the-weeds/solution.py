def take_out_the_weeds(bed, weed):
    keep = 0
    for plant in bed:
        if plant != weed:
            bed[keep] = plant
            keep += 1
    del bed[keep:]
