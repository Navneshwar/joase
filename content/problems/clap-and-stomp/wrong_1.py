def clap_and_stomp(n):
    said = []
    for number in range(1, n):
        word = "Clap" * (number % 3 == 0) + "Stomp" * (number % 5 == 0)
        said.append(word or str(number))
    return said
