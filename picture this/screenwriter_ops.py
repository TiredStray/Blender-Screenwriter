import bpy

from . import fountain_io


def get_text_data(context):
    """Return the preferred Fountain text datablock for formatting."""
    return fountain_io.get_preferred_text(context, getattr(context, "edit_text", None))


def get_current_line(text):
    if not text:
        return None
    try:
        line_index = int(getattr(text, "current_line_index", 0))
    except Exception:
        return None

    if line_index < 0 or line_index >= len(text.lines):
        return None
    return text.lines[line_index]


def set_line_text(text, content):
    if not text:
        return False
    line = get_current_line(text)
    if not line:
        return False
    line.body = content
    return True


def clean_text(text_body):
    """Strip whitespace and surrounding parentheses"""
    body = text_body.strip()
    # Remove all leading '(' and trailing ')'
    body = body.lstrip("(").rstrip(")")
    return body.strip()

class SCREENWRITER_OT_format_header(bpy.types.Operator):
    """Format current line as Scene Header"""
    bl_idname = "screenwriter.format_header"
    bl_label = "Scene Header"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            self.report({'WARNING'}, 'No Fountain text available. Import a .fountain file first.')
            return {'CANCELLED'}

        fix_view_settings(context)
        line = get_current_line(text)
        if not line:
            self.report({'WARNING'}, 'No valid current line available.')
            return {'CANCELLED'}

        content = clean_text(line.body).upper()
        set_line_text(text, content)
        return {'FINISHED'}

class SCREENWRITER_OT_format_action(bpy.types.Operator):
    """Format current line as Action"""
    bl_idname = "screenwriter.format_action"
    bl_label = "Action"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            self.report({'WARNING'}, 'No Fountain text available. Import a .fountain file first.')
            return {'CANCELLED'}

        fix_view_settings(context)
        line = get_current_line(text)
        if not line:
            self.report({'WARNING'}, 'No valid current line available.')
            return {'CANCELLED'}

        content = clean_text(line.body)
        set_line_text(text, content)
        return {'FINISHED'}

class SCREENWRITER_OT_format_character(bpy.types.Operator):
    """Format current line as Character"""
    bl_idname = "screenwriter.format_character"
    bl_label = "Character"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            self.report({'WARNING'}, 'No Fountain text available. Import a .fountain file first.')
            return {'CANCELLED'}

        fix_view_settings(context)
        line = get_current_line(text)
        if not line:
            self.report({'WARNING'}, 'No valid current line available.')
            return {'CANCELLED'}

        indent = " " * 22
        content = indent + clean_text(line.body).upper()
        set_line_text(text, content)
        return {'FINISHED'}

def fix_view_settings(context):
    """Disable syntax highlighting for screenplay look"""
    try:
        # Try to access current space
        if context.space_data and context.space_data.type == 'TEXT_EDITOR':
            context.space_data.show_syntax_highlight = False
    except:
        pass # Better safe than sorry to avoid crash

class SCREENWRITER_OT_format_dialogue(bpy.types.Operator):
    """Format current line as Dialogue"""
    bl_idname = "screenwriter.format_dialogue"
    bl_label = "Dialogue"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            self.report({'WARNING'}, 'No Fountain text available. Import a .fountain file first.')
            return {'CANCELLED'}

        fix_view_settings(context)
        line = get_current_line(text)
        if not line:
            self.report({'WARNING'}, 'No valid current line available.')
            return {'CANCELLED'}

        indent = " " * 10
        content = indent + clean_text(line.body)
        set_line_text(text, content)
        return {'FINISHED'}

class SCREENWRITER_OT_format_parenthetical(bpy.types.Operator):
    """Format current line as Parenthetical"""
    bl_idname = "screenwriter.format_parenthetical"
    bl_label = "Parenthetical"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            self.report({'WARNING'}, 'No Fountain text available. Import a .fountain file first.')
            return {'CANCELLED'}

        fix_view_settings(context)
        line = get_current_line(text)
        if not line:
            self.report({'WARNING'}, 'No valid current line available.')
            return {'CANCELLED'}

        content = clean_text(line.body)
        content = "(" + content + ")"
        indent = " " * 16
        set_line_text(text, indent + content)
        return {'FINISHED'}

class SCREENWRITER_OT_format_transition(bpy.types.Operator):
    """Format current line as Transition"""
    bl_idname = "screenwriter.format_transition"
    bl_label = "Transition"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            self.report({'WARNING'}, 'No Fountain text available. Import a .fountain file first.')
            return {'CANCELLED'}

        fix_view_settings(context)
        line = get_current_line(text)
        if not line:
            self.report({'WARNING'}, 'No valid current line available.')
            return {'CANCELLED'}

        indent = " " * 42
        content = indent + clean_text(line.body).upper()
        set_line_text(text, content)
        return {'FINISHED'}

classes = [
    SCREENWRITER_OT_format_header,
    SCREENWRITER_OT_format_action,
    SCREENWRITER_OT_format_character,
    SCREENWRITER_OT_format_dialogue,
    SCREENWRITER_OT_format_parenthetical,
    SCREENWRITER_OT_format_transition,
]

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
