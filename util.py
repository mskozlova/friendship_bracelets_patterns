import re


def is_hex_colour(s):
    hexa_code = re.compile(r"^#([a-fA-F0-9]{6}|[a-fA-F0-9]{3})$")
    return bool(re.match(hexa_code, s))


def add(point_2d, vector_2d):
    assert len(point_2d) == 2
    assert len(vector_2d) == 2
    return (point_2d[0] + vector_2d[0], point_2d[1] + vector_2d[1])


def draw_arrow(draw, center, radius, direction, colour):
    dir_multiplier = 1
    if direction == "left":
        dir_multiplier = -1
    draw.line(
        [
            add(center, (-radius // 2, -dir_multiplier * radius // 2)),
            add(center, (radius // 2, dir_multiplier * radius // 2))
        ],
        fill=colour,
        width=2
    )
    # TODO: add arrow point
    
    
def draw_thread(draw, knot_center, length, width, direction, fill):
    dir_multiplier = 1
    if direction == "left":
        dir_multiplier = -1
    draw.polygon(
        [
            add(knot_center, (-width // 2 - dir_multiplier * width // 2, 0)),
            add(knot_center, (width // 2 - dir_multiplier * width // 2, 0)),
            add(knot_center, (width // 2 + dir_multiplier * (length // 2 - width // 2), -length)),
            add(knot_center, (-width // 2 + dir_multiplier * (length // 2 - width // 2), -length)),
        ],
        fill=fill
    )
