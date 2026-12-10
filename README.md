# Brazo liviano para cuadricóptero F450 mediante diseño generativo — datos y modelos

**Trabajo de Grado** · Juan Pablo Ávila · Universidad Nacional de Colombia, Sede La Paz
**Director:** Prof. Francisco Javier Burgos Flórez · Diciembre de 2026

> *English summary.* Computational comparison of the stock F450 quadcopter arm and a generative-design arm in PLA (Autodesk Fusion), under four load cases (thrust, thrust ± motor torque, landing) and three joint models (24 static FE configurations). The redesigned arm is 22.3 % lighter, 4.4–17× stiffer at the motor axis (5.6–22× per unit mass) and is the only one meeting the 2 mm functional limit; its advantage shrinks with realistic joint compliance and it shows torsion–bending coupling. This repository holds every number reported, with its source file.

## 1. Pregunta de investigación

¿Bajo qué condiciones de carga y de unión el brazo generativo ofrece mayor rigidez por unidad de masa y cumple el requisito funcional frente al brazo original?

**Requisito funcional:** desplazamiento vertical del eje del motor $U_y \le 2$ mm con el empuje máximo (11,8 N), equivalente a ≈1° de inclinación del motor.

## 2. Resultado principal

| | Original F450 | Generativo v2 |
|---|---|---|
| Masa del brazo | 48,473 g | **37,659 g (−22,3 %)** |
| Masa del chasis (4 brazos + placas) | 267,2 g | **223,9 g (−16,2 %)** |
| $U_y$ en el eje, empuje, U1 / U2 / U3 | 5,49 / 5,61 / 6,09 mm ✗ | **0,67 / 0,72 / 1,05 mm ✓** |
| Peor caso de empuje (T+, U3) | 6,08 mm ✗ | **1,40 mm ✓** |
| Rigidez por unidad de masa (generativo / original) | — | **5,6 a 21,6 veces** |

![Desplazamiento del eje del motor](figures/Fig_campaign_Uy_U1_U2_U3.png)

**Mapa de aplicabilidad** (relación de rigidez por unidad de masa, generativo / original):

![Mapa de aplicabilidad](figures/Fig_applicability_map.png)

Hallazgos:
1. El brazo generativo es más rígido en las **24 configuraciones** y es el único que cumple los 2 mm.
2. **La ventaja depende de la unión:** en empuje pasa de 10,5 (U1) a 10,0 (U2) y 7,5 (U3) veces por unidad de masa. Con un brazo tan rígido, la flexibilidad de la unión domina la respuesta (U2→U3: +8 % en el original, +46 % en el generativo).
3. **Acoplamiento torsión–flexión solo en el generativo** (geometría asimétrica): el par del motor (±250 N·mm) cambia $U_y$ en ±0,35 mm en las tres uniones; en el original ≤0,01 mm. Con U3, el par desplaza lateralmente el eje del motor hasta −3,2 mm (original 0,27 mm). Peor caso: T+.
4. Los picos de esfuerzo junto a apoyos ideales (U1) y conectores rígidos (U3) son **singularidades del modelo**: no convergen con la malla y desaparecen al cambiar el apoyo; fuera de ellos el generativo trabaja por debajo de ~8 MPa (límite elástico 50 MPa).
5. Equilibrio verificado: la reacción coincide con la carga aplicada (11,799 / 8,80 N) en todos los informes.

## 3. Modelo de simulación

| Aspecto | Definición |
|---|---|
| Software | Autodesk Fusion 2706.1.17 (licencia educativa), Simulación → Tensión estática, resuelto en la nube |
| Material | PLA_TDG_E325: E = 3250 MPa, ν = 0,36, ρ = 1,24 g/cm³, σy = 50 MPa (ficha técnica UltiMaker PLA). Isótropo, lineal |
| Brazo generativo v2 | Zona central del resultado generativo + raíz y asiento del motor **idénticos** al original (comparación controlada) |
| Cargas | **T:** 11,8 N (+Y) en la cara superior del asiento del motor · **T+ / T−:** T + momento ±250 N·mm alrededor del eje del motor (SunnySky X2216 880KV, hélice 10×4,7, 14,8 V) · **L:** 8,8 N (+Y) en la punta de la pata (aterrizaje 3 g, estático equivalente) |
| Unión U1 | 4 caras de contacto de la raíz fijas (empotramiento ideal) |
| Unión U2 | Solo las paredes de los agujeros de tornillo de la raíz fijas (12 caras) |
| Unión U3 | Brazo entre dos placas de PLA de 3 mm; contacto de **separación** brazo–placa; 6 conectores de cuerpo rígido en los agujeros (tornillos M2,5); placas fijas en su extremo hacia el centro del dron |
| Malla | Tetraedros parabólicos, tamaño absoluto 1,5 mm, elementos curvos, mínimo 20 %, ángulo de giro 35° |
| Medición funcional | $U_y$ = promedio de 4 sondas en el borde del agujero central del asiento (punta, raíz, dos lados); también $U_x$ y $U_z$ |

**Independencia de malla** (caso T, U1; 1,0 / 1,5 / 2,0 mm): $U_y$ varía 0,6 % (generativo, 181 k–494 k elementos) y 0,4 % (original, 905 k–1,30 M elementos). Las mallas se ordenan por número de elementos, porque el mallador de Fusion genera más elementos con 2,0 mm que con 1,5 mm en estas geometrías. Ver `data/mesh_independence_T_U1.csv`.

## 4. Contenido del repositorio

| Carpeta / archivo | Contenido |
|---|---|
| `data/campaign_24_configurations.csv` | Las 24 simulaciones: 4 sondas, $U_y$, $U_x$, $U_z$ en el eje, elementos, Von Mises máx. y ubicación, reacción, informe de origen |
| `data/comparison_reference_vs_redesigned.csv` | Relación de desplazamientos, rigidez k = F/$U_y$, rigidez por unidad de masa y cumplimiento de 2 mm |
| `data/mesh_independence_T_U1.csv` | Estudio de independencia de malla de ambos brazos |
| `data/Registro_datos_Fusion_TDG.xlsx` | Registro maestro con fórmulas (matriz, comparación, malla, viga, lista de figuras) |
| `figures/` | Figuras de resultados (PNG y PDF) |
| `figures/fusion/` | Capturas de Fusion: mapas de $U_y$, $U_x$ (T+, U3), Von Mises (U3, escala 0–15 MPa), montaje U3, restricciones U1/U2 y cargas |
| [Release v1.0](https://github.com/JuanAvila28/TDG_brazo_F450_generativo/releases/tag/v1.0) → `informes_independencia_malla.zip` | Informes HTML de Fusion y datos del solucionador (elementos, calidad de malla) |
| [Release v1.0](https://github.com/JuanAvila28/TDG_brazo_F450_generativo/releases/tag/v1.0) → `informes_campana_U3.zip` | Informes HTML de Fusion de los 8 estudios U3 (reacciones, máximos, configuración) |
| `models/` | Geometrías STEP/STL de ambos brazos |
| [Release v1.0](https://github.com/JuanAvila28/TDG_brazo_F450_generativo/releases/tag/v1.0) → `.f3d` y `Arm_U3_brazo_y_placas.step` | Archivos de Fusion con todos los estudios y ensamble U3 (brazo + placas) |
| `manuscript/` | Manuscrito del artículo (versión de trabajo) |
| `scripts/build_tables_figures.py` | Regenera las tablas CSV y las figuras a partir del registro |

Los informes HTML se abren en cualquier navegador. Los estudios U1 y U2 están respaldados por el registro, los archivos del solucionador y los propios archivos .f3d (abrir en Fusion → Simulación).

## 5. Origen del modelo original

Brazo del marco DJI F450 tomado del modelo *F450 Quadcopter Drone Frame* de GrabCAD (autor: **Sarthak Nashirabadkar**, publicado el 14/09/2025; archivos SolidWorks y STEP): https://grabcad.com/library/f450-quadcopter-drone-frame-1 . Uso sujeto a los Términos de uso de GrabCAD; el modelo original no se redistribuye aquí salvo el brazo, como referencia geométrica de la comparación (archivos `Arm_original.*`). La raíz y el asiento del motor del brazo generativo v2 provienen de este modelo.

## 6. Limitaciones

- Análisis estático lineal con material isótropo; no incluye la anisotropía de la impresión 3D ni ensayo físico (trabajo futuro).
- La carga de aterrizaje es un estático equivalente.
- Los conectores rígidos de U3 idealizan los tornillos sin precarga y concentran esfuerzo en el borde de los agujeros.
- Placas del chasis fuera del alcance de la optimización.

## 7. Uso de inteligencia artificial

Se usó un asistente de IA (Claude, Anthropic) para guiar algunos pasos en Fusion, organizar los datos y redactar documentación. Todas las simulaciones fueron ejecutadas por el autor en Autodesk Fusion; cada valor reportado proviene de un informe o captura de Fusion incluido en este repositorio.
