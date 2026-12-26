def clap_and_stomp(n):
    return ["Clap" if i % 3 == 0 else "Stomp" if i % 5 == 0 else "ClapStomp" if i % 15 == 0 else str(i) for i in range(1, n + 1)]
