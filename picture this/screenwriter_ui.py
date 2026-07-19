import bpy

class SCREENWRITER_PT_main_panel(bpy.types.Panel):
    """Creates a Panel in the Text Editor UI"""
    bl_label = "Picture This"
    bl_idname = "SCREENWRITER_PT_main_panel"
    bl_space_type = 'TEXT_EDITOR'
    bl_region_type = 'UI'
    bl_category = "Picture This"

    def draw(self, context):
        layout = self.layout

        col = layout.column(align=True)
        col.label(text="Draft outside Blender")
        col.label(text="Use a real text editor")
        col.operator("screenwriter.import_fountain", text="Import Fountain File", icon="FILE_BLEND")
        col.operator("screenwriter.format_fountain", text="Format Imported Fountain", icon="FILE_REFRESH")
        col.operator("screenwriter.save_fountain", text="Save Fountain", icon="FILE_TICK")

        col.separator()
        col.operator("screenwriter.sync_scenes", text="Sync to Scenes", icon="SCENE_DATA")
        col.operator("screenwriter.bridge_to_whippet", text="Bridge to Whippet", icon="LINKED")
        col.operator("screenwriter.spawn_script_assets", text="Spawn Script Assets", icon="OUTLINER_OB_EMPTY")

        row = layout.row(align=True)
        row.operator("screenwriter.export_fountain", text="Export")

def register():
    bpy.utils.register_class(SCREENWRITER_PT_main_panel)

def unregister():
    bpy.utils.unregister_class(SCREENWRITER_PT_main_panel)
