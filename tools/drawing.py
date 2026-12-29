import re
import xml.etree.ElementTree as xml

import pathops
from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path.parser import parse_path

# The names and the dark colours are those of Catppuccin Macchiato.
COLOURS = {
    "#f4dbd6": "#d3917f",  # rosewater
    "#f0c6c6": "#cf7b7b",  # flamingo
    "#f5bde6": "#cf6fb0",  # pink
    "#c6a0f6": "#8059cf",  # mauve
    "#ed8796": "#d25560",  # red
    "#ee99a0": "#d86a6a",  # maroon
    "#f5a97f": "#dc7a3e",  # peach
    "#eed49f": "#dba21f",  # yellow
    "#a6da95": "#4c9d4a",  # green
    "#8bd5ca": "#2f9e8f",  # teal
    "#91d7e3": "#2f9fc0",  # sky
    "#7dc4e4": "#3592b3",  # sapphire
    "#8aadf4": "#4a7fd6",  # blue
    "#b7bdf8": "#6f7ddb",  # lavender
    "#cad3f5": "#5f646f",  # text
    "#a5adcb": "#7d828d",  # subtext
    "#8087a2": "#868b95",  # overlay
    "#6e738d": "#a0a4ae",  # dim overlay
}

CAPS = {"round": pathops.LineCap.ROUND_CAP, "butt": pathops.LineCap.BUTT_CAP}
JOINS = {"round": pathops.LineJoin.ROUND_JOIN, "miter": pathops.LineJoin.MITER_JOIN}


def outline(element):
    get = lambda name: float(element.get(name, 0))
    tag = element.tag.split("}")[-1]
    if tag == "path":
        return element.get("d")
    if tag in ("circle", "ellipse"):
        x, y = get("cx"), get("cy")
        rx = get("rx") or get("r")
        ry = get("ry") or get("r")
        return f"M{x - rx} {y}a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0z"
    if tag == "rect":
        x, y, w, h, r = map(get, ("x", "y", "width", "height", "rx"))
        if not r:
            return f"M{x} {y}h{w}v{h}h{-w}z"
        arc = lambda dx, dy: f"a{r} {r} 0 0 1 {dx} {dy}"
        return (
            f"M{x + r} {y}h{w - 2 * r}{arc(r, r)}v{h - 2 * r}{arc(-r, r)}"
            f"h{2 * r - w}{arc(-r, -r)}v{2 * r - h}{arc(r, -r)}z"
        )
    raise ValueError(f"<{tag}> isn't supported")


def moved(element):
    transform = Transform()
    for name, args in re.findall(r"(\w+)\(([^)]*)\)", element.get("transform", "")):
        args = [float(arg) for arg in re.split(r"[\s,]+", args.strip())]
        if name == "translate":
            transform = transform.translate(*args)
        elif name == "scale":
            transform = transform.scale(*args)
        elif name == "rotate":
            angle, x, y = (args + [0, 0])[:3]
            turned = transform.translate(x, y).rotate(angle * 3.141592653589793 / 180)
            transform = turned.translate(-x, -y)
        else:
            raise ValueError(f"{name}() isn't supported")
    return transform


def shape(element):
    drawn, transform = outline(element), moved(element)
    whole = pathops.Path()

    def draw(stroke):
        path = pathops.Path()
        parse_path(drawn, TransformPen(path.getPen(glyphSet=None), transform))
        if stroke:
            cap = CAPS[element.get("stroke-linecap", "round")]
            join = JOINS[element.get("stroke-linejoin", "round")]
            path.stroke(float(element.get("stroke-width", 1)), cap, join, 4)
            path.convertConicsToQuads(0.02)
        elif element.get("fill-rule") == "evenodd":
            path.fillType = pathops.FillType.EVEN_ODD
        path.simplify(fix_winding=True)
        whole.addPath(path)

    if element.get("fill", "none") != "none":
        draw(False)
    if element.get("stroke", "none") != "none":
        draw(True)
    whole.simplify(fix_winding=True)
    return whole


def layers(source):
    done = []
    for element in xml.parse(source).getroot():
        drawn = shape(element)
        if element.get("class") == "cut":
            cut = [(c, pathops.op(p, drawn, pathops.PathOp.DIFFERENCE)) for c, p in done]
            done = [(colour, path) for colour, path in cut if len(path)]
            continue
        colours = {element.get("fill"), element.get("stroke")} - {None, "none"}
        (colour,) = colours
        if done and done[-1][0] == colour:
            drawn = pathops.op(done.pop()[1], drawn, pathops.PathOp.UNION)
        done.append((colour, drawn))
    return done


def number(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    text = "0" if text in ("-0", "") else text
    return re.sub(r"^(-?)0\.", r"\1.", text)


def written(path):
    pen = SVGPathPen(None, ntos=number)
    path.draw(pen)
    return pen.getCommands()


def pictures(source):
    done = [(colour, written(path)) for colour, path in layers(source)]

    def picture(colours):
        paths = "".join(f'<path fill="{colours(c)}" d="{d}"/>' for c, d in done)
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{paths}</svg>\n'

    return {"dark": picture(lambda colour: colour), "light": picture(COLOURS.get)}
