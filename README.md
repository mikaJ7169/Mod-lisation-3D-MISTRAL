# Aether GT

Maquette conceptuelle d’une voiture futuriste créée avec **FreeCAD 1.0** et son API Python.

![Aperçu de l’Aether GT](preview.png)

## Dimensions

| Axe | Dimension réelle | Enveloppe maximale |
|---|---:|---:|
| Longueur | 300 mm | 300 mm |
| Largeur | 99 mm | 100 mm |
| Hauteur | 85,42 mm | 200 mm |

La maquette respecte donc le volume maximal demandé de **10 × 30 × 20 cm**.

## Contenu

- `futuristic_car.FCStd` : document FreeCAD modifiable, composé de 35 éléments.
- `futuristic_car.step` : échange CAO, réimporté et validé avec FreeCAD.
- `futuristic_car.stl` : maillage 3D de la maquette.
- `preview.png` : aperçu sous deux angles.
- `validation.json` : dimensions et résultats des contrôles.
- `model.py` : script Python générant la géométrie avec FreeCAD.
- `render_preview.py` : script générant l’aperçu PNG.

## Régénérer la maquette

Avec FreeCAD installé et sa commande console disponible :

```bash
freecadcmd model.py
freecadcmd render_preview.py
```

Les scripts utilisent le dossier dans lequel ils se trouvent comme dossier de sortie.

## Vérifications effectuées

- réouverture du document FCStd ;
- validité des 35 formes FreeCAD ;
- respect de l’enveloppe maximale ;
- export puis réimportation du STEP ;
- lecture du STL et contrôle de ses 169 282 facettes.

Il s’agit d’une maquette conceptuelle multi-corps. Pour une impression 3D, une union des volumes et des contrôles supplémentaires de fabricabilité peuvent être nécessaires.
