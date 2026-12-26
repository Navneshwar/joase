def odd_house_parades(houses, k):
    start = odd = runs = 0
    for number in houses:
        odd += number % 2
        while odd > k:
            odd -= houses[start] % 2
            start += 1
        runs += odd == k
    return runs
