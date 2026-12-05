BLOCKS = [f"BLOK-{i}" for i in range(1, 7)]

DEVICES = (
    [(f"SOIL-{b+1:02d}-{d}", "soil", BLOCKS[b]) for b in range(6) for d in (10, 30, 60)]
    + [(f"WEATHER-{i}", "weather", "LAHAN") for i in (1, 2)]
    + [(f"VALVE-{b+1:02d}", "valve", BLOCKS[b]) for b in range(6)]
)
