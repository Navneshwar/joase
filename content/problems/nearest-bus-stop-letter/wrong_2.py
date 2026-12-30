def nearest_bus_stop_letter(text, letter):
    return [abs(i - text.index(letter)) for i in range(len(text))]
