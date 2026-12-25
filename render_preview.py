import json
import os

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(OUTPUT_DIR, "validation.json"), encoding="utf-8") as handle:
    report = json.load(handle)
length, width, height = report["actual_mm"]
doc = App.openDocument(os.path.join(OUTPUT_DIR, "futuristic_car.FCStd"))

colors = {
    "Carrosserie": (0.08, 0.28, 0.55, 1.0),
    "Vitrage": (0.05, 0.65, 0.78, 0.72),
    "Châssis": (0.08, 0.09, 0.12, 1.0),
    "Aérodynamique": (0.12, 0.15, 0.20, 1.0),
    "Éclairage": (0.05, 0.85, 1.0, 1.0),
    "Roue": (0.12, 0.14, 0.17, 1.0),
}

meshes = []
for obj in doc.Objects:
    if not hasattr(obj, "Shape") or obj.Shape.isNull():
        continue
    vertices, triangles = obj.Shape.tessellate(0.9)
    points = np.array([(v.x, v.y, v.z) for v in vertices], dtype=float)
    faces = np.array(triangles, dtype=int)
    color = colors.get(obj.Category, (0.3, 0.3, 0.3, 1.0))
    if obj.Name.startswith("Tire"):
        color = (0.025, 0.03, 0.04, 1.0)
    elif obj.Name.startswith("Rim"):
        color = (0.55, 0.60, 0.65, 1.0)
    elif obj.Name.startswith("Hub") or obj.Name.startswith("Ring"):
        color = (0.02, 0.85, 1.0, 1.0)
    elif obj.Name == "Taillight":
        color = (1.0, 0.03, 0.06, 1.0)
    elif obj.Name.startswith("Headlight"):
        color = (0.85, 0.95, 1.0, 1.0)
    meshes.append((points, faces, color))


def normalize(vector):
    return vector / np.linalg.norm(vector)


def render_view(ax, camera, title):
    view = normalize(np.array(camera, dtype=float))
    right = normalize(np.cross(np.array([0.0, 0.0, 1.0]), view))
    up = normalize(np.cross(view, right))
    light = normalize(np.array([-0.4, -0.6, 1.0]))
    polygons = []
    facecolors = []
    depths = []
    for points, faces, base_color in meshes:
        projected = np.column_stack((points @ right, points @ up))
        depth = points @ view
        for face in faces:
            triangle = points[face]
            normal = np.cross(triangle[1] - triangle[0], triangle[2] - triangle[0])
            norm = np.linalg.norm(normal)
            if norm < 1e-9:
                continue
            normal = normal / norm
            if np.dot(normal, view) < 0:
                normal = -normal
            intensity = 0.42 + 0.58 * max(0.0, float(np.dot(normal, light)))
            rgba = tuple(min(1.0, channel * intensity) for channel in base_color[:3]) + (base_color[3],)
            polygons.append(projected[face])
            facecolors.append(rgba)
            depths.append(float(np.mean(depth[face])))
    order = np.argsort(depths)
    collection = PolyCollection(
        [polygons[index] for index in order],
        facecolors=[facecolors[index] for index in order],
        edgecolors="none",
    )
    ax.add_collection(collection)
    all_projected = np.vstack(polygons)
    minimum = all_projected.min(axis=0)
    maximum = all_projected.max(axis=0)
    margin = np.maximum((maximum - minimum) * 0.08, 5.0)
    ax.set_xlim(minimum[0] - margin[0], maximum[0] + margin[0])
    ax.set_ylim(minimum[1] - margin[1], maximum[1] + margin[1])
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.set_title(title, color=(0.08, 0.12, 0.18), fontsize=15, pad=12)


fig, axes = plt.subplots(1, 2, figsize=(16, 8), facecolor=(0.91, 0.94, 0.97))
render_view(axes[0], (4.0, -6.0, 2.8), "Vue avant trois quarts")
render_view(axes[1], (-4.0, -6.0, 2.8), "Vue arrière trois quarts")
fig.suptitle(
    "VOITURE FUTURISTE  |  {:.0f} × {:.1f} × {:.1f} mm".format(length, width, height),
    color=(0.06, 0.12, 0.20),
    fontsize=19,
    y=0.97,
)
fig.text(
    0.5,
    0.025,
    "Enveloppe maximale respectée : 300 × 100 × 200 mm",
    color=(0.20, 0.35, 0.45),
    ha="center",
    fontsize=11,
)
fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.08, wspace=0.08)
fig.savefig(os.path.join(OUTPUT_DIR, "preview.png"), dpi=170, facecolor=fig.get_facecolor())
App.closeDocument(doc.Name)
print("PREVIEW_RESULT=" + os.path.join(OUTPUT_DIR, "preview.png"))
