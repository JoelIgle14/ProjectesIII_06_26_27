import math
import unreal

# =============================================================================
# BEYOND THE FLOCK — Blocking V4:
# - Altar elevado sobre la colina (Z=+420) y rotado mirando hacia la rampa.
# - Sin muro colgante contradictorio tras el Molinillo: ahora el Molinillo te
#   sube para superar un obstaculo ALTO por arriba y hacer un planeo largo.
# - Gestion real de stamina: solo 2 Orbes en toda la Ruta A y 1 en Ruta B.
# =============================================================================

ROOT_FOLDER = "Blocking_Isla1"
F_ISLA = f"{ROOT_FOLDER}/01_IslaPrincipal"
F_RUTA_A = f"{ROOT_FOLDER}/02_MiniIsla1_RutaA"
F_RUTA_B = f"{ROOT_FOLDER}/03_MiniIsla1_RutaB_Tormenta"

MESH_CYLINDER = "/Engine/BasicShapes/Cylinder"
MESH_CUBE = "/Engine/BasicShapes/Cube"

MAT_SUELO = "/Game/LevelPrototyping/Materials/MI_PrototypeGrid_Gray"
MAT_OBSTACULO = "/Game/LevelPrototyping/Materials/MI_PrototypeGrid_TopDark"
MAT_SECRETO = "/Game/LevelPrototyping/Materials/MI_PrototypeGrid_Gray_02"

BP_ALTAR = "/Game/Content/General/ColorSystem/BP_Altar"
BP_CHARGE = "/Game/Content/General/ColorSystem/ItemCharge"
BP_DEADZONE = "/Game/Content/Map/AC_DeadZone"
BP_ORBE = "/Game/Content/Objetos/BP_OrbeStamina"
BP_NUBE_TEMP = "/Game/Content/Objetos/BP_NubeTemporal"
BP_REBOTE = "/Game/Content/Objetos/BP_ReboteImpacto"
BP_MOLINILLO = "/Game/Content/Objetos/BP_Molinillo"
BP_ORBITA = "/Game/Content/Objetos/NubeClima/BP_OrbitaNubes"
BP_COLECCIONABLE = "/Game/Content/Objetos/coleccionables/AC_sphere_collecionable"

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def load_safe(path):
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if not asset:
        unreal.log_warning(f"[Blocking] No se encontro el asset: {path}")
    return asset


def clear_previous_blocking():
    removed = 0
    for actor in actor_sub.get_all_level_actors():
        folder = str(actor.get_folder_path())
        if folder == ROOT_FOLDER or folder.startswith(ROOT_FOLDER + "/"):
            actor_sub.destroy_actor(actor)
            removed += 1
    if removed:
        unreal.log(f"[Blocking] Limpiados {removed} actores previos de '{ROOT_FOLDER}'.")


def spawn_shape(label, folder, mesh_asset, mat_asset, loc, scale, rot=(0.0, 0.0, 0.0), no_stamina=False):
    v_loc = unreal.Vector(*loc)
    r_rot = unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])
    actor = actor_sub.spawn_actor_from_class(unreal.StaticMeshActor, v_loc, r_rot)
    if not actor:
        return None
    if mesh_asset:
        actor.static_mesh_component.set_static_mesh(mesh_asset)
    if mat_asset:
        actor.static_mesh_component.set_material(0, mat_asset)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    if no_stamina:
        tags = list(actor.tags)
        tags.append(unreal.Name("NoStamina"))
        actor.tags = tags
    return actor


def spawn_bp(label, folder, bp_path, loc, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0)):
    asset = load_safe(bp_path)
    if not asset:
        return None
    v_loc = unreal.Vector(*loc)
    r_rot = unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])
    actor = actor_sub.spawn_actor_from_object(asset, v_loc, r_rot)
    if not actor:
        unreal.log_warning(f"[Blocking] No se pudo spawnear BP: {bp_path}")
        return None
    if scale != (1.0, 1.0, 1.0):
        actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    return actor


def try_set_prop(actor, prop_names, value):
    if not actor:
        return False
    for name in prop_names:
        try:
            actor.set_editor_property(name, value)
            return True
        except Exception:
            pass
    return False


def build_blocking():
    cyl = load_safe(MESH_CYLINDER)
    cube = load_safe(MESH_CUBE)
    mat_suelo = load_safe(MAT_SUELO)
    mat_obs = load_safe(MAT_OBSTACULO)
    mat_sec = load_safe(MAT_SECRETO)

    # Colina con cima en Z=+300; Altar apoyado encima en Z=+420 mirando a la rampa (Yaw 217)
    ALTAR_X, ALTAR_Y, ALTAR_Z = 1700.0, 700.0, 420.0

    with unreal.ScopedEditorTransaction("Generar Blocking V4 Isla 1 (Limpio y Espacioso)"):
        clear_previous_blocking()

        # =====================================================================
        # 1. ISLA PRINCIPAL (70m) + ALTAR SOBRE COLINA MIRANDO A LA RAMPA
        # =====================================================================
        spawn_shape("IslaPrincipal_Base_70m", F_ISLA, cyl, mat_suelo,
                    loc=(0, 0, -150), scale=(70.0, 70.0, 3.0))

        spawn_shape("Colina_Altar", F_ISLA, cyl, mat_suelo,
                    loc=(ALTAR_X, ALTAR_Y, 150), scale=(16.0, 16.0, 3.0))

        ang_rad = math.radians(37.0)
        ramp_dist = 1060.0
        rx = ALTAR_X - math.cos(ang_rad) * ramp_dist
        ry = ALTAR_Y - math.sin(ang_rad) * ramp_dist
        spawn_shape("Rampa_Altar", F_ISLA, cube, mat_suelo,
                    loc=(rx, ry, 145), scale=(7.5, 5.2, 0.4), rot=(0.0, 22.0, 37.0))

        spawn_shape("Pradera_Colina_Oeste", F_ISLA, cyl, mat_suelo,
                    loc=(-1750, 950, 45), scale=(15.0, 15.0, 1.3))
        spawn_shape("Pradera_Colina_Sur", F_ISLA, cyl, mat_suelo,
                    loc=(950, -1950, 55), scale=(13.0, 13.0, 1.5))

        ps = actor_sub.spawn_actor_from_class(
            unreal.PlayerStart,
            unreal.Vector(-1600, -1800, 110),
            unreal.Rotator(roll=0.0, pitch=0.0, yaw=37.0),
        )
        if ps:
            ps.set_actor_label("PlayerStart_Pradera")
            ps.set_folder_path(F_ISLA)

        # Altar encima de la colina y rotado mirando hacia la rampa (Yaw = 217)
        altar = spawn_bp("BP_Altar_Central", F_ISLA, BP_ALTAR,
                         loc=(ALTAR_X, ALTAR_Y, ALTAR_Z), rot=(0.0, 0.0, 217.0))
        ok_lvl = try_set_prop(altar, ["CurrentLevel", "current_level"], 0)
        ok_rad = try_set_prop(altar, ["LevelRadii", "level_radii"], [0.0, 1200.0, 2100.0, 3300.0])
        if altar and not (ok_lvl and ok_rad):
            unreal.log_warning("[Blocking] Revisa en BP_Altar_Central: CurrentLevel = 0 y LevelRadii = [0, 1200, 2100, 3300].")

        spawn_shape("Piedra_Carga1_Facil", F_ISLA, cube, mat_suelo,
                    loc=(350, -500, 35), scale=(2.2, 2.2, 0.7))
        spawn_bp("ItemCharge_01_Facil", F_ISLA, BP_CHARGE, loc=(350, -500, 130))

        spawn_bp("AC_DeadZone_Global", F_ISLA, BP_DEADZONE,
                 loc=(6000, 700, -1100), scale=(360.0, 280.0, 4.0))

        # Orbita global de 5 nubes grandes alrededor de TODA la isla (por fuera, R=4300 > 3500)
        orbita = spawn_bp("BP_OrbitaNubes_Isla", F_ISLA, BP_ORBITA, loc=(0, 0, 1550))
        ok_rad_orb = try_set_prop(orbita, ["RadioOrbita", "radio_orbita"], 4300.0)
        ok_tam_orb = try_set_prop(orbita, ["TamanoGeneral", "tamano_general"], 4.0)
        ok_climas = False
        if orbita:
            try:
                cur_list = orbita.get_editor_property("ListaClimas")
                enum_cls = type(cur_list[0]) if len(cur_list) > 0 else None
                if enum_cls is not None:
                    # 5 nubes: Tormenta(1), Lluvia(3), Termica(2), Ninguno(0), Tormenta(1)
                    vals = list(enum_cls)
                    if len(vals) >= 4:
                        new_list = [vals[1], vals[3], vals[2], vals[0], vals[1]]
                        orbita.set_editor_property("ListaClimas", new_list)
                        ok_climas = True
            except Exception:
                pass
            try:
                orbita.call_method("RerunConstructionScripts")
            except Exception:
                pass
        if orbita and not (ok_rad_orb and ok_tam_orb and ok_climas):
            unreal.log_warning(
                "[Blocking] Revisa en BP_OrbitaNubes_Isla: RadioOrbita=4300, TamanoGeneral=4.0 y 5 elementos en ListaClimas."
            )

        # =====================================================================
        # 2. MINI-ISLA 1 — RUTA A (SOLO 2 ORBES, MAS DISTANCIA, CERO CONTRADICCION)
        # =====================================================================

        # Tramo 1: Muro Flotante (con cresta resbaladiza) + Orbe 1
        spawn_shape("M1_01_MuroFlotante", F_RUTA_A, cube, mat_obs,
                    loc=(4350, 700, 1120), scale=(1.0, 5.8, 5.2), no_stamina=True)
        spawn_shape("M1_01_MuroCresta", F_RUTA_A, cube, mat_obs,
                    loc=(4350, 700, 1405), scale=(1.2, 5.8, 1.2), rot=(0.0, 45.0, 0.0), no_stamina=True)
        spawn_bp("M1_01b_OrbeStamina_1", F_RUTA_A, BP_ORBE, loc=(4850, 700, 1480))

        # Tramo 2: Nube Temporal 1 -> Caida en picado 700cm al ReboteImpacto
        spawn_bp("M1_02a_NubeTemporal_1", F_RUTA_A, BP_NUBE_TEMP, loc=(6000, 620, 1220))
        spawn_bp("M1_02b_ReboteImpacto_Valle", F_RUTA_A, BP_REBOTE, loc=(6950, 680, 520))

        # Tramo 3: Molinillo flotante -> te dispara MUY ALTO para superar el Muro Alto
        # por ARRIBA y hacer un planeo largo sobre el vacio!
        spawn_bp("M1_03a_Molinillo_Flotante", F_RUTA_A, BP_MOLINILLO, loc=(8300, 640, 1180))
        spawn_shape("M1_03b_MuroAlto_PostMolinillo", F_RUTA_A, cube, mat_obs,
                    loc=(9650, 660, 1420), scale=(1.2, 8.0, 6.4), no_stamina=True)
        spawn_shape("M1_03b_MuroAlto_Cresta", F_RUTA_A, cube, mat_obs,
                    loc=(9650, 660, 1770), scale=(1.4, 8.0, 1.4), rot=(0.0, 45.0, 0.0), no_stamina=True)

        # Tramo 4: Distancia larga de planeo (solo 1 Orbe + 1 NubeTemporal hasta la meta!)
        spawn_bp("M1_04a_OrbeStamina_2", F_RUTA_A, BP_ORBE, loc=(11200, 680, 1520))
        spawn_bp("M1_04b_NubeTemporal_2", F_RUTA_A, BP_NUBE_TEMP, loc=(12650, 700, 1340))

        # Meta: Mini-Isla 1 bien lejana (X=14300, superficie Z=+1565) + Carga 2
        spawn_shape("M1_05_MiniIsla1_Meta", F_RUTA_A, cyl, mat_suelo,
                    loc=(14300, 720, 1440), scale=(12.0, 12.0, 2.5))
        spawn_bp("ItemCharge_02_MiniIsla1", F_RUTA_A, BP_CHARGE, loc=(14300, 720, 1655))

        # =====================================================================
        # 3. MINI-ISLA 1 — RUTA B (Bien abierta en abanico al Noreste, ~38m lejos
        #    de Ruta A para que no puedas desviarte a recargar stamina!)
        #    Usa la nube de Tormenta de BP_OrbitaNubes_Isla (R=4300, Z=1550)
        # =====================================================================

        # Arco Roto gigante orientado en diagonal (Yaw=22) desde la orbita (3040,3040) al Balcon (7900,4450)
        arc_x, arc_y, arc_z = 5450.0, 3700.0, 1580.0
        arc_yaw = 18.0
        a_rad = math.radians(arc_yaw)
        # Vector perpendicular al arco para separar los 2 pilares +-300cm
        px = -math.sin(a_rad) * 300.0
        py = math.cos(a_rad) * 300.0
        spawn_shape("M1B_Arco_PilarNorte", F_RUTA_B, cube, mat_obs,
                    loc=(arc_x + px, arc_y + py, arc_z), scale=(1.2, 1.2, 6.2), rot=(0.0, 0.0, arc_yaw), no_stamina=True)
        spawn_shape("M1B_Arco_PilarSur", F_RUTA_B, cube, mat_obs,
                    loc=(arc_x - px, arc_y - py, arc_z), scale=(1.2, 1.2, 6.2), rot=(0.0, 0.0, arc_yaw), no_stamina=True)
        spawn_shape("M1B_Arco_Dintel", F_RUTA_B, cube, mat_obs,
                    loc=(arc_x, arc_y, arc_z + 360.0), scale=(1.4, 7.2, 0.9), rot=(0.0, 0.0, arc_yaw), no_stamina=True)
        spawn_shape("M1B_Arco_Cresta", F_RUTA_B, cube, mat_obs,
                    loc=(arc_x, arc_y, arc_z + 440.0), scale=(1.5, 7.2, 1.5), rot=(0.0, 45.0, arc_yaw), no_stamina=True)

        # Islote-Balcon Secreto + Coleccionable #1 (a ~38 metros al Norte de Ruta A!)
        spawn_shape("M1B_IsloteBalcon_Secreto", F_RUTA_B, cube, mat_sec,
                    loc=(7900, 4450, 1560), scale=(7.0, 5.5, 1.8), rot=(0.0, 0.0, 20.0))
        spawn_bp("Coleccionable_01_Balcon", F_RUTA_B, BP_COLECCIONABLE, loc=(7900, 4450, 1740))

        # Enlace largo en diagonal desde el Balcon hasta Mini-Isla 1 (solo 1 Orbe + 2 NubesTemp)
        spawn_bp("M1B_NubeTemporal_Enlace1", F_RUTA_B, BP_NUBE_TEMP, loc=(9950, 3250, 1500))
        spawn_bp("M1B_OrbeEnlace", F_RUTA_B, BP_ORBE, loc=(11550, 2300, 1560))
        spawn_bp("M1B_NubeTemporal_Enlace2", F_RUTA_B, BP_NUBE_TEMP, loc=(13000, 1480, 1420))

    unreal.log("==============================================================")
    unreal.log("[Blocking V4.1] LISTO! Ruta B abierta 38m al Norte (cero cheese de stamina desde Ruta A).")
    unreal.log("==============================================================")


if __name__ == "__main__":
    build_blocking()
