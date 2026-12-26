"""Draw the opening scene: two constellations of five sigils over a river of light.

What it does: builds every shape from circles, star polygons and curves, with no picture file.
Who calls it: tools/build_docs.py for the first figure of the README and of the page.
What it returns: SVG text without the outer tag, for a canvas of any size.

    stars -> river -> threads between rivals -> links between team mates -> ten sigils -> scene()
"""

# Angles of the star polygons.
import math

# A fixed seed gives the same sky on every build.
import random

# Team mates are joined in pairs.
from itertools import combinations

# A place on the canvas.
type Point = tuple[float, float]
# Colours of the two teams: cold on the left and warm on the right.
TEAMS = ("#5cc8ff", "#ff8f6b")
# Five star shapes, as corners and step: each seat has its own sigil on both sides.
SHAPES = ((5, 2), (7, 3), (6, 1), (8, 3), (9, 4))
# Places of the five sigils of the left team, as shares of the canvas.
SEATS = ((0.29, 0.17), (0.11, 0.33), (0.30, 0.50), (0.10, 0.68), (0.27, 0.85))


# A star polygon joins every n-th corner of a ring.
def _star(radius: float, corners: int, step: int, turn: float = 0.0) -> str:
    """Return the path of a star polygon around the origin."""
    # Corners in the order of the pen; a step of 2 or more makes the lines cross.
    angles = [2 * math.pi * index * step / corners - math.pi / 2 + turn for index in range(corners)]
    # Two decimals keep the file small.
    return "M" + "L".join(f"{radius * math.cos(a):.2f} {radius * math.sin(a):.2f}" for a in angles) + "Z"


# One sigil is an abstract sign, with no letter and no figure in it.
def _sigil(place: Point, radius: float, shape: tuple[int, int], colour: str, delay: float) -> str:
    """Return a glowing sigil made of a halo, two rings, a star and an orbiting spark."""
    # Corners and step of the star.
    corners, step = shape
    # Size of the star inside the rings.
    star = _star(radius * 0.74, corners, step)
    # A small dot on the outer ring in front of each corner.
    ticks = "".join(
        # The angle of the corner gives the place of the dot.
        f'<circle cx="{radius * math.cos(a):.2f}" cy="{radius * math.sin(a):.2f}" r="{radius * 0.055:.2f}" '
        # The dots have the colour of the team.
        f'fill="{colour}"/>'
        # One dot for each corner of the star.
        for a in (2 * math.pi * index / corners - math.pi / 2 for index in range(corners))
    )
    # The orbit is a circle drawn as two arcs, because motion needs a path.
    ring = radius * 1.28
    # From the right side of the ring, all the way round.
    orbit = f"M{ring:.1f} 0A{ring:.1f} {ring:.1f} 0 1 1 {-ring:.1f} 0A{ring:.1f} {ring:.1f} 0 1 1 {ring:.1f} 0"
    # The outer group holds the place, because the float animation replaces any transform of its own group.
    return (
        # Place on the canvas, then the slow float with its own start.
        f'<g transform="translate({place[0]:.1f} {place[1]:.1f})">'
        # A negative delay starts each sigil at another point of the movement.
        f'<g class="float" style="animation-delay:-{delay:.1f}s">'
        # The halo makes the sigil shine on the dark ground.
        f'<circle r="{radius * 2.1:.1f}" fill="{colour}" fill-opacity=".20" filter="url(#hero-soft)"/>'
        # A dark plate hides the threads behind the sign.
        f'<circle r="{radius:.1f}" fill="#0d1418" stroke="{colour}" stroke-width="{radius * 0.06:.2f}"/>'
        # The faint path of the spark.
        f'<circle r="{ring:.1f}" fill="none" stroke="{colour}" stroke-opacity=".35" stroke-dasharray="2 7"/>'
        # The same star twice: wide and soft, then thin and bright.
        f'<path d="{star}" fill="{colour}" fill-opacity=".10" stroke="{colour}" stroke-opacity=".35" '
        # The soft line is under the bright one.
        f'stroke-width="{radius * 0.16:.2f}" stroke-linejoin="round"/>'
        # The bright line gives the shape.
        f'<path d="{star}" fill="none" stroke="#fdfefe" stroke-width="{radius * 0.045:.2f}" stroke-linejoin="round"/>'
        # A smaller star, turned, forms the heart.
        f'<path class="twinkle" d="{_star(radius * 0.3, corners, step, math.pi / corners)}" fill="{colour}"/>'
        # The dots on the ring.
        f"{ticks}"
        # The spark goes round for ever.
        f'<circle class="dot" r="{radius * 0.09:.2f}" fill="#ffffff" aria-hidden="true">'
        # Each spark has its own speed, so the scene never repeats at once.
        f'<animateMotion dur="{7 + delay:.1f}s" repeatCount="indefinite" path="{orbit}"/></circle></g></g>'
    )


# The river runs down the middle in long bends.
def _bend(width: float, height: float, shift: float) -> str:
    """Return one line of the river, moved sideways by `shift`."""
    # The middle of the canvas.
    middle = width / 2 + shift
    # How far the bends go to each side.
    swing = width * 0.045
    # Four bends from top to bottom.
    step = height / 4
    # Start over the upper edge, so no end can be seen.
    path = f"M{middle:.1f} -10"
    # Bends alternate between left and right.
    for index in range(4):
        # The side of this bend.
        side = swing if index % 2 else -swing
        # Two control points on the same side give a round bend.
        path += (
            # The first control point leaves the last bend.
            f"C{middle + side:.1f} {index * step + step * 0.33:.1f} "
            # The second one leads back to the middle, where the next bend starts.
            f"{middle + side:.1f} {index * step + step * 0.67:.1f} {middle:.1f} {(index + 1) * step + 10:.1f}"
        )
    # One open line from top to bottom.
    return path


# A thread of energy leaves one bank and lands on the other.
def _thread(start: Point, end: Point, colour: str, weight: float, seconds: float, delay: float) -> str:
    """Return a curved thread with a spark that travels along it."""
    # The thread rises over the river like a thrown line.
    lift = abs(end[0] - start[0]) * 0.16
    # A single curve with both control points at the same height above its ends.
    third = (end[0] - start[0]) / 3
    # From the first sigil to the second.
    path = (
        # The start and the first control point.
        f"M{start[0]:.1f} {start[1]:.1f}C{start[0] + third:.1f} {start[1] - lift:.1f} "
        # The second control point and the end.
        f"{end[0] - third:.1f} {end[1] - lift:.1f} {end[0]:.1f} {end[1]:.1f}"
    )
    # The line stays still and the spark shows its direction.
    return (
        # A soft wide line under a thin one looks like light.
        f'<path d="{path}" fill="none" stroke="{colour}" stroke-opacity=".12" stroke-width="{weight * 4:.1f}"/>'
        # The thin line.
        f'<path d="{path}" fill="none" stroke="{colour}" stroke-opacity=".6" stroke-width="{weight:.1f}"/>'
        # A spark shows which way the thread goes.
        f'<circle class="dot" r="{weight * 2:.1f}" fill="#ffffff" aria-hidden="true">'
        # A negative start puts the sparks out of step.
        f'<animateMotion dur="{seconds:.1f}s" begin="-{delay:.1f}s" repeatCount="indefinite" path="{path}"/></circle>'
    )


# The whole scene, from the sky to the sigils.
def scene(width: float, height: float, size: float) -> str:
    """Return the scene for a canvas; `size` is the radius of a sigil."""
    # The same sky on every build.
    dice = random.Random(11)
    # Colours that several shapes share.
    parts = [
        # Soft light for halos and river; the wide area keeps the glow of the narrow river from being cut.
        '<defs><filter id="hero-soft" x="-3" y="-1" width="7" height="3">',
        # The strength of the blur follows the size of the sigils.
        f'<feGaussianBlur stdDeviation="{size * 0.5:.1f}"/>',
        # The ground is lit from the left in blue and from the right in orange.
        f'</filter><linearGradient id="hero-sky"><stop offset="0" stop-color="{TEAMS[0]}" stop-opacity=".22"/>',
        # The middle stays dark, so that the river shines.
        '<stop offset=".5" stop-color="#0b0d0e" stop-opacity="0"/>',
        # The warm side.
        f'<stop offset="1" stop-color="{TEAMS[1]}" stop-opacity=".20"/></linearGradient>',
        # The water changes from violet to mint on its way down.
        '<linearGradient id="hero-water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8b7bff"/>',
        # The lower end of the water.
        '<stop offset=".5" stop-color="#5ee6d0"/><stop offset="1" stop-color="#7c8bff"/></linearGradient>',
        # Nothing may leave the canvas, or the river would run over the title.
        f'<clipPath id="hero-edge"><rect width="{width:g}" height="{height:g}" rx="16"/></clipPath></defs>',
        # Everything below is cut at that edge.
        '<g clip-path="url(#hero-edge)">',
        # The two lights of the sky.
        f'<rect width="{width:g}" height="{height:g}" rx="16" fill="url(#hero-sky)"/>',
    ]
    # Many small stars and a few bright ones.
    for index in range(150):
        # Anywhere on the canvas.
        x, y = dice.uniform(6, width - 6), dice.uniform(6, height - 6)
        # Most stars are tiny.
        radius = dice.choice((0.6, 0.8, 1.0, 1.7)) * size / 26
        # Every fourth star changes its light.
        moving = f' class="twinkle" style="animation-delay:-{dice.uniform(0, 4):.1f}s"' if index % 4 == 0 else ""
        # A white dot of varying strength.
        parts.append(f'<circle{moving} cx="{x:.1f}" cy="{y:.1f}" r="{radius:.2f}" fill="#fff" fill-opacity=".55"/>')
    # The glow of the water, wide and soft.
    parts.append(
        # A blurred wide line.
        f'<path d="{_bend(width, height, 0)}" fill="none" stroke="url(#hero-water)" stroke-width="{size * 3:.1f}" '
        # Half visible, so stars shine through.
        'stroke-opacity=".5" filter="url(#hero-soft)"/>'
    )
    # The body of the water.
    parts.append(
        # Narrower than the glow.
        f'<path d="{_bend(width, height, 0)}" fill="none" stroke="url(#hero-water)" '
        # Strong enough to separate the two banks.
        f'stroke-width="{size * 1.7:.1f}" stroke-opacity=".38"/>'
    )
    # Currents: thin lines with sparks that float down.
    for index in range(7):
        # Seven lines side by side.
        line = _bend(width, height, (index - 3) * size * 0.24)
        # A bright thin line.
        parts.append(f'<path d="{line}" fill="none" stroke="#e9fffb" stroke-opacity=".28" stroke-width="1"/>')
        # A spark on the current.
        parts.append(
            # Small and white.
            f'<circle class="dot" r="{size * 0.075:.2f}" fill="#fff" aria-hidden="true">'
            # Each current has its own speed.
            f'<animateMotion dur="{9 + index * 1.7:.1f}s" begin="-{index * 2.3:.1f}s" '
            # The spark returns to the top for ever.
            f'repeatCount="indefinite" path="{line}"/></circle>'
        )
    # The left team.
    left: list[Point] = [(x * width, y * height) for x, y in SEATS]
    # The right team is its mirror image.
    right: list[Point] = [(width - x, y) for x, y in left]
    # Each sigil sends a thread to its rival, and three also reach a neighbour.
    for index in range(5):
        # The team that sends changes from seat to seat.
        ends = (left[index], right[index]) if index % 2 == 0 else (right[index], left[index])
        # The thread has the colour of the sender.
        parts.append(_thread(*ends, TEAMS[index % 2], size * 0.06, 5.5 + index * 0.8, index * 1.3))
    # Threads to a neighbour show that every pick meets every other one.
    for index, (start, end) in enumerate(((left[1], right[2]), (right[3], left[2]), (left[4], right[3]))):
        # Thinner than the main threads.
        parts.append(_thread(start, end, "#d9ccff", size * 0.035, 8.0 + index, index * 2.1))
    # The lines of each constellation.
    for team, colour in zip((left, right), TEAMS, strict=True):
        # Only neighbours are joined, so the shape stays light.
        for (one, start), (two, end) in combinations(enumerate(team), 2):
            # Seats that are at most two steps apart.
            if two - one <= 2:
                # A dotted line, as in a star map.
                parts.append(
                    # From centre to centre; the sigils cover the ends.
                    f'<path d="M{start[0]:.1f} {start[1]:.1f}L{end[0]:.1f} {end[1]:.1f}" stroke="{colour}" '
                    # Pale, because the threads are the main thing.
                    f'stroke-opacity=".45" stroke-width="{size * 0.045:.2f}" '
                    # Round points in place of dashes.
                    'stroke-dasharray="1 6" stroke-linecap="round"/>'
                )
        # The five sigils over their lines.
        for index, (place, shape) in enumerate(zip(team, SHAPES, strict=True)):
            # Different sizes give depth.
            radius = size * (1.12 if index % 2 == 0 else 0.92)
            # Each one floats with its own delay.
            parts.append(_sigil(place, radius, shape, colour, index * 1.3))
    # Close the clipped group and join all parts.
    return "".join([*parts, "</g>"])
