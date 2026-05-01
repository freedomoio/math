TOURIST_TYPES = {
    "普通游客": {
        "stimulate": 0.8,
        "immerse": 0.9,
        "interact": 0.7,
        "leisure": 0.6,
    },
    "家庭亲子游": {
        "stimulate": 0.3,
        "immerse": 0.8,
        "interact": 1.0,
        "leisure": 0.9,
    },
    "情侣游": {
        "stimulate": 0.9,
        "immerse": 1.0,
        "interact": 0.6,
        "leisure": 0.8,
    },
}


def utility(attraction, tourist_type):
    w = TOURIST_TYPES.get(tourist_type, TOURIST_TYPES["普通游客"])
    p_type = attraction["type"]
    p_dur = attraction["duration"]
    p_pop = attraction["popularity"]
    return w.get(p_type, 0.5) * (p_dur * 0.3 + p_pop * 2.0)
