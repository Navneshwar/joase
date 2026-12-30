def club_of_x_friends(numbers):
    return next((x for x in numbers if sum(n >= x for n in numbers) == x), -1)
