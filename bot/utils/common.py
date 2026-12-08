import math


def get_ids_fo_chank(max_id: int) -> list[list[int]]:
    chank = 10

    return [
        list(range(i * chank, min(i * chank + chank, max_id)))
        for i in range(math.ceil(max_id / chank))
    ]
