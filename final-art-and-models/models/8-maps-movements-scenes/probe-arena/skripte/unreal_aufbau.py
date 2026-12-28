# Arena-Probestück in Unreal aufstellen. NICHT in Unreal getestet (auf der Cloud-Maschine gibt es kein Unreal).
# Vorher: alle .glb und Texturen nach /Game/ProbeArena importieren (Interchange, Nanite an, Maßstab 1).
# Ausführen: Werkzeuge > Python-Skript ausführen.
import unreal, json, os
ZIEL = '/Game/ProbeArena'
DATEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aufstellung.json')
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
netze = {}
for a in reg.get_assets_by_path(ZIEL, recursive=True):
    if str(a.asset_class_path.asset_name) == 'StaticMesh':
        netze[str(a.asset_name)] = a.get_asset()
aktoren = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
fehlt = set()
for gruppe, teile in json.load(open(DATEN, encoding='utf-8')).items():
    akt = aktoren.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
    akt.set_actor_label('Arena_' + gruppe)          # Arena_dreh um die z-Achse drehen = Brücke dreht
    wurzel = sds.k2_gather_subobject_data_for_instance(akt)[0]
    for name, orte in teile.items():
        if name not in netze:
            fehlt.add(name); continue
        p = unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=unreal.HierarchicalInstancedStaticMeshComponent)
        h, _ = sds.add_new_subobject(p)
        k = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(sds.k2_find_subobject_data_from_handle(h))
        k.set_static_mesh(netze[name])
        k.set_mobility(unreal.ComponentMobility.MOVABLE if gruppe == 'dreh' else unreal.ComponentMobility.STATIC)
        k.add_instances([unreal.Transform(unreal.Vector(*o[:3]), unreal.Quat(*o[3:7]).rotator(), unreal.Vector(*o[7:])) for o in orte], False)
if fehlt: unreal.log_warning('Nicht gefunden: ' + ', '.join(sorted(fehlt)))
