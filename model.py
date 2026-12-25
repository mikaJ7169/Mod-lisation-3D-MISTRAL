import json
import math
import os

import FreeCAD as App
import Mesh
import Part

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
MAX_LENGTH = 300.0
MAX_WIDTH = 100.0
MAX_HEIGHT = 200.0


def smoothstep(value):
    return value * value * (3.0 - 2.0 * value)


def interpolate_controls(controls, steps=5):
    sections = []
    for index in range(len(controls) - 1):
        start = controls[index]
        end = controls[index + 1]
        for step in range(steps):
            ratio = smoothstep(step / steps)
            sections.append(tuple(start[k] + (end[k] - start[k]) * ratio for k in range(len(start))))
    sections.append(controls[-1])
    return sections


def superellipse_section(x, half_width, bottom, top, power=4.0, count=32):
    middle = (bottom + top) / 2.0
    half_height = (top - bottom) / 2.0
    points = []
    for index in range(count):
        angle = 2.0 * math.pi * index / count
        cosine = math.cos(angle)
        sine = math.sin(angle)
        y = half_width * math.copysign(abs(cosine) ** (2.0 / power), cosine)
        z = middle + half_height * math.copysign(abs(sine) ** (2.0 / power), sine)
        points.append(App.Vector(x, y, z))
    return Part.makePolygon(points + [points[0]])


def loft(controls, power):
    sections = interpolate_controls(controls)
    wires = [superellipse_section(*row, power=power) for row in sections]
    return Part.makeLoft(wires, True, False)


def cylinder(radius, length, base, direction=(0, 1, 0)):
    return Part.makeCylinder(radius, length, App.Vector(*base), App.Vector(*direction))


doc = App.newDocument("FuturisticCar")
shape_objects = []


def add_shape(name, label, shape, category):
    if shape.isNull() or not shape.isValid():
        raise RuntimeError("Forme invalide: " + name)
    obj = doc.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    obj.addProperty("App::PropertyString", "Category", "Classification")
    obj.Category = category
    shape_objects.append(obj)
    return obj


body_controls = [
    (-149, 18, 28, 40),
    (-142, 30, 23, 46),
    (-125, 38, 19, 52),
    (-95, 42, 17, 56),
    (-50, 43, 16, 59),
    (0, 42, 16, 58),
    (50, 42, 16, 56),
    (95, 40, 18, 51),
    (125, 34, 21, 45),
    (142, 25, 25, 39),
    (149, 17, 28, 36),
]
body = loft(body_controls, 4.0)
for x in (-93, 93):
    for y in (-55, 30):
        arch = cylinder(28, 25, (x, y, 25))
        body = body.cut(arch)
body = body.removeSplitter()
add_shape("Body", "Carrosserie profilée", body, "Carrosserie")

canopy_controls = [
    (-72, 18, 49, 53),
    (-58, 27, 50, 64),
    (-35, 31, 51, 77),
    (-5, 31, 52, 84),
    (25, 28, 52, 80),
    (50, 22, 50, 66),
    (70, 14, 47, 54),
    (78, 8, 46, 50),
]
canopy = loft(canopy_controls, 3.0)
add_shape("Canopy", "Habitacle vitré", canopy, "Vitrage")

add_shape("Chassis", "Châssis", Part.makeBox(260, 60, 8, App.Vector(-130, -30, 10)), "Châssis")
add_shape("FrontSplitter", "Lame avant", Part.makeBox(30, 76, 4, App.Vector(120, -38, 16)), "Aérodynamique")
add_shape("RearDiffuser", "Diffuseur arrière", Part.makeBox(30, 74, 6, App.Vector(-150, -37, 14)), "Aérodynamique")
for side in (-1, 1):
    y = 40 if side > 0 else -43
    add_shape(
        "SideSkirt" + ("Left" if side > 0 else "Right"),
        "Bas de caisse",
        Part.makeBox(140, 3, 5, App.Vector(-70, y, 14)),
        "Aérodynamique",
    )

for x in (-93, 93):
    axle = "Front" if x > 0 else "Rear"
    for side in (-1, 1):
        side_name = "Left" if side > 0 else "Right"
        prefix = axle + side_name
        center_y = side * 41.5
        center_z = 25
        outer = cylinder(25, 14, (x, center_y - 7, center_z))
        inner = cylinder(16, 16, (x, center_y - 8, center_z))
        tire = outer.cut(inner)
        rim = cylinder(16.2, 14.2, (x, center_y - 7.1, center_z))
        hub = cylinder(5, 15, (x, center_y - 7.5, center_z))
        ring = Part.makeTorus(
            19,
            0.7,
            App.Vector(x, side * 48.8, center_z),
            App.Vector(0, side, 0),
        )
        add_shape("Tire" + prefix, "Pneu " + prefix, tire, "Roue")
        add_shape("Rim" + prefix, "Jante " + prefix, rim, "Roue")
        add_shape("Hub" + prefix, "Moyeu " + prefix, hub, "Roue")
        add_shape("Ring" + prefix, "Anneau lumineux " + prefix, ring, "Éclairage")

for side in (-1, 1):
    suffix = "Left" if side > 0 else "Right"
    headlight_y = 8 if side > 0 else -20
    add_shape(
        "Headlight" + suffix,
        "Feu avant",
        Part.makeBox(4, 12, 3, App.Vector(146, headlight_y, 34)),
        "Éclairage",
    )
    side_y = 42 if side > 0 else -43.5
    add_shape(
        "SideLight" + suffix,
        "Signature lumineuse latérale",
        Part.makeBox(70, 1.5, 2, App.Vector(-35, side_y, 44)),
        "Éclairage",
    )
    stalk_y = 22 if side > 0 else -36
    pod_y = 34 if side > 0 else -40
    add_shape(
        "CameraStalk" + suffix,
        "Support caméra",
        Part.makeBox(8, 14, 2, App.Vector(42, stalk_y, 60)),
        "Aérodynamique",
    )
    add_shape(
        "CameraPod" + suffix,
        "Caméra latérale",
        Part.makeBox(10, 6, 4, App.Vector(41, pod_y, 59)),
        "Aérodynamique",
    )
    support_y = 26 if side > 0 else -30
    add_shape(
        "SpoilerSupport" + suffix,
        "Support aileron",
        Part.makeBox(8, 4, 18, App.Vector(-128, support_y, 50)),
        "Aérodynamique",
    )

add_shape("Taillight", "Bande lumineuse arrière", Part.makeBox(4, 36, 3, App.Vector(-150, -18, 36)), "Éclairage")
add_shape("SpoilerWing", "Aileron arrière", Part.makeBox(30, 86, 4, App.Vector(-145, -43, 68)), "Aérodynamique")

specs = doc.addObject("App::FeaturePython", "Specifications")
specs.Label = "Dimensions et limites"
for name, value in (("MaximumLength", MAX_LENGTH), ("MaximumWidth", MAX_WIDTH), ("MaximumHeight", MAX_HEIGHT)):
    specs.addProperty("App::PropertyLength", name, "Enveloppe maximale")
    setattr(specs, name, value)
for name in ("ActualLength", "ActualWidth", "ActualHeight"):
    specs.addProperty("App::PropertyLength", name, "Dimensions réelles")
    specs.setEditorMode(name, 1)
specs.addProperty("App::PropertyString", "Description", "Présentation")
specs.Description = "Voiture futuriste profilée à habitacle vitré et roues carénées"

doc.recompute()
compound = Part.makeCompound([obj.Shape for obj in shape_objects])
bounds = compound.BoundBox
if bounds.XLength > MAX_LENGTH + 1e-6 or bounds.YLength > MAX_WIDTH + 1e-6 or bounds.ZLength > MAX_HEIGHT + 1e-6:
    raise RuntimeError("L'enveloppe maximale est dépassée")
specs.ActualLength = bounds.XLength
specs.ActualWidth = bounds.YLength
specs.ActualHeight = bounds.ZLength

fcstd_path = os.path.join(OUTPUT_DIR, "futuristic_car.FCStd")
step_path = os.path.join(OUTPUT_DIR, "futuristic_car.step")
stl_path = os.path.join(OUTPUT_DIR, "futuristic_car.stl")
doc.saveAs(fcstd_path)
Part.export(shape_objects, step_path)
Mesh.export(shape_objects, stl_path, 0.8)

reimported = Part.read(step_path)
if not reimported.isValid():
    raise RuntimeError("Le STEP réimporté est invalide")
reimported_bounds = reimported.BoundBox
for actual, imported, label in (
    (bounds.XLength, reimported_bounds.XLength, "longueur"),
    (bounds.YLength, reimported_bounds.YLength, "largeur"),
    (bounds.ZLength, reimported_bounds.ZLength, "hauteur"),
):
    if abs(actual - imported) > 1e-5:
        raise RuntimeError("La " + label + " STEP ne correspond pas")

report = {
    "freecad_version": App.Version()[:3],
    "maximum_mm": [MAX_LENGTH, MAX_WIDTH, MAX_HEIGHT],
    "actual_mm": [bounds.XLength, bounds.YLength, bounds.ZLength],
    "valid_objects": len(shape_objects),
    "step_solids": len(reimported.Solids),
    "step_valid": reimported.isValid(),
    "within_envelope": True,
    "files": {os.path.basename(path): os.path.getsize(path) for path in (fcstd_path, step_path, stl_path)},
}
with open(os.path.join(OUTPUT_DIR, "validation.json"), "w", encoding="utf-8") as handle:
    json.dump(report, handle, indent=2, ensure_ascii=False)
print("MODEL_RESULT=" + json.dumps(report, ensure_ascii=False))
App.closeDocument(doc.Name)
