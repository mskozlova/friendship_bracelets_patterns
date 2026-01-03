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