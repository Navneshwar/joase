def take_out_the_weeds(bed, weed):
    for plant in bed:
        if plant == weed:
            bed.remove(plant)
