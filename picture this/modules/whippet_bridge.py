import bpy


def ensure_collection(parent_collection, name):
    """Create or reuse a child collection under the supplied parent collection."""
    # Blender collections are the closest thing to folders for organizing scene data.
    # This helper ensures the bridge can safely re-run without duplicating collections.
    collection = bpy.data.collections.get(name)
    if collection is None:
        collection = bpy.data.collections.new(name)
        parent_collection.children.link(collection)
    elif parent_collection.children.get(collection.name) is None:
        parent_collection.children.link(collection)
    return collection


def sanitize_name(name, max_length=63):
    """Trim names so they remain Blender-safe and compatible with Blender's name limits."""
    return name.strip()[:max_length]


class SCREENWRITER_OT_bridge_to_whippet(bpy.types.Operator):
    """Create Whippet-friendly collections and scenes from Screenwriter scenes."""
    bl_idname = "screenwriter.bridge_to_whippet"
    bl_label = "Bridge to Whippet"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        # Start from the active scene so the bridge can attach its own Whippet hierarchy
        # under the current Blender project structure.
        root_scene = context.scene
        root_collection = ensure_collection(root_scene.collection, "Whippet_Shots")

        # Use the existing Blender scenes as the source of truth for bridging work.
        # The default Blender "Scene" entry is ignored so the bridge stays focused on
        # the Picture This-generated content.
        source_scenes = [scene for scene in bpy.data.scenes if scene.name != "Scene"]
        if not source_scenes:
            source_scenes = [root_scene]

        created_collections = 0
        created_scenes = 0

        for source_scene in source_scenes:
            # Create one Whippet collection per source scene. These collections are meant
            # to be the bridge target for downstream tools that expect shot-like grouping.
            scene_collection = ensure_collection(root_collection, sanitize_name(f"Whippet_{source_scene.name}"))
            scene_collection["is_whippet_shot"] = True
            scene_collection["whippet_managed"] = 1
            scene_collection["whippet_source_scene"] = source_scene.name

            # Create or reuse a matching Blender scene so the bridge also exposes a
            # scene-level object that can be consumed by downstream pipelines.
            whippet_scene_name = sanitize_name(f"Whippet_{source_scene.name}")
            whippet_scene = bpy.data.scenes.get(whippet_scene_name)
            if whippet_scene is None:
                whippet_scene = bpy.data.scenes.new(name=whippet_scene_name)
                created_scenes += 1

            scene_collection["whippet_scene_name"] = whippet_scene.name
            scene_collection["whippet_sequence_name"] = whippet_scene.name

            # Copy the scene's collection structure under the new Whippet collection so
            # nested scene data is preserved as a hierarchy rather than flattened away.
            for child_collection in [c for c in source_scene.collection.children if c.name != "Whippet_Shots"]:
                nested_collection = ensure_collection(scene_collection, sanitize_name(child_collection.name))
                nested_collection["is_whippet_shot"] = True
                nested_collection["whippet_managed"] = 1
                nested_collection["whippet_source_scene"] = source_scene.name
                nested_collection["whippet_source_collection"] = child_collection.name
                nested_collection["whippet_sequence_name"] = whippet_scene.name

            if scene_collection.name not in {child.name for child in root_collection.children}:
                created_collections += 1

        if created_collections == 0 and created_scenes == 0:
            self.report({'INFO'}, "Whippet bridge already up to date.")
            return {'FINISHED'}

        self.report({'INFO'}, f"Bridged {len(source_scenes)} scene(s) into Whippet collections and {created_scenes} scene(s).")
        return {'FINISHED'}


classes = (
    SCREENWRITER_OT_bridge_to_whippet,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
