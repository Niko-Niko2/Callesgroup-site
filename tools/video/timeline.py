"""One timeline for the intro video's picture (gen.py), sound (audio.py) and filming (film.py).
120 bpm: a beat is 0.5 s and a bar is 2 s. Scene changes sit on bar lines; the moments inside a scene sit on beats
where they can, so the music lands with the picture. Change a time here and both the picture and the sound move."""
BPM = 120; BEAT = 0.5; BAR = 2.0; END = 40.0
SCENES = {"s1": [0, 4], "s1b": [4, 6], "s2": [6, 10], "s3": [10, 16], "s4": [16, 24], "s5": [24, 30], "s6": [30, 34], "s7": [34, 40]}
CUTS = [0, 6, 10, 16, 24, 30, 34, 40]          # one video file per stretch while filming
POSTER_AT = 3.3                                 # the still shown before the video plays
SEARCH = "roofer near me"; NAME = "Garcia Roofing"
EV = {
    # 1 the problem
    "type1": 0.25, "type1cps": 18, "l1": 0.5, "results": [1.1, 1.2, 1.3], "notfound": 1.5, "nextguy": 2.5,
    "losing": 4.0, "losing2": 4.5,
    # 2 the headline (the music drops here)
    "drop": 6.0, "hd1": 6.25, "hd2": 6.5, "underline": 7.0, "sub2": 7.5,
    # 3 the phone sample
    "type2": 10.6, "type2cps": 14, "swatches": [12.0, 13.0, 14.0, 15.0], "pals": [1, 2, 3, 4],
    # 4 the three steps
    "steps": [16.5, 18.5, 20.5],
    # 5 the prices
    "cards": 24.25, "roll": 24.5, "ding": 26.0, "tag": 26.5, "care": 27.0, "pulse": 28.0,
    # 6 trust
    "h6": 30.0, "sub6": 30.5, "items": [31.0, 31.5, 32.0, 32.5],
    # 7 call to action
    "lock7": 34.0, "h7a": 34.25, "h7b": 34.5, "button": 35.5, "contact": 36.0, "tap": 37.0,
}
