import bpy


addon_keymaps = []


def get_text_data(context):
    """Return the active text datablock from the Text Editor.

    This is a small helper that makes the rest of the operators easier to read.
    It tries the usual Blender editor locations for the active text.
    """
    text = getattr(context, "edit_text", None)
    if not text and hasattr(context, "space_data") and context.space_data.type == "TEXT_EDITOR":
        text = context.space_data.text
    return text


def get_current_line(text):
    """Return the current line from a text datablock, if it exists."""
    if not text:
        return None
    if text.current_line_index < 0 or text.current_line_index >= len(text.lines):
        return None
    return text.lines[text.current_line_index]


def set_line_text(text, content):
    """Replace the content of the current line in the active text datablock."""
    if not text:
        return
    line = get_current_line(text)
    if line:
        line.body = content


def clean_text(text_body):
    """Strip whitespace and surrounding parentheses.

    This makes the formatting operators behave more predictably when the user
    writes screenplay lines with extra spaces or parenthetical punctuation.
    """
    body = text_body.strip()
    body = body.lstrip("(").rstrip(")")
    return body.strip()


def apply_case_to_current_line(text, transform):
    """Change the case of the current line to uppercase or lowercase."""
    line = get_current_line(text)
    if not line:
        return False

    content = clean_text(line.body)
    if transform == "upper":
        content = content.upper()
    elif transform == "lower":
        content = content.lower()

    line.body = content
    return True


def apply_alignment_to_current_line(text, alignment):
    """Align the current line left, center, or right using a simple padding width."""
    line = get_current_line(text)
    if not line:
        return False

    content = clean_text(line.body)
    width = 40

    if alignment == "left":
        new_content = content
    elif alignment == "center":
        padding = max(0, width - len(content))
        left_padding = padding // 2
        new_content = " " * left_padding + content
    elif alignment == "right":
        padding = max(0, width - len(content))
        new_content = " " * padding + content
    else:
        new_content = content

    line.body = new_content
    return True


def fix_view_settings(context):
    """Disable syntax highlighting for the screenplay look."""
    try:
        if context.space_data and context.space_data.type == "TEXT_EDITOR":
            context.space_data.show_syntax_highlight = False
    except Exception:
        pass


class SCREENWRITER_OT_format_header(bpy.types.Operator):
    """Format current line as Scene Header"""
    bl_idname = "screenwriter.format_header"
    bl_label = "Scene Header"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}

        fix_view_settings(context)
        line = get_current_line(text)
        content = clean_text(line.body).upper()

        set_line_text(text, content)
        return {"FINISHED"}


class SCREENWRITER_OT_format_action(bpy.types.Operator):
    """Format current line as Action"""
    bl_idname = "screenwriter.format_action"
    bl_label = "Action"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}

        fix_view_settings(context)
        line = get_current_line(text)
        content = clean_text(line.body)
        set_line_text(text, content)
        return {"FINISHED"}


class SCREENWRITER_OT_format_character(bpy.types.Operator):
    """Format current line as Character"""
    bl_idname = "screenwriter.format_character"
    bl_label = "Character"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}

        fix_view_settings(context)
        line = get_current_line(text)
        indent = " " * 22
        content = indent + clean_text(line.body).upper()
        set_line_text(text, content)
        return {"FINISHED"}


class SCREENWRITER_OT_uppercase_text(bpy.types.Operator):
    """Uppercase the current line of screenplay text."""
    bl_idname = "screenwriter.uppercase_text"
    bl_label = "Uppercase"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}
        fix_view_settings(context)
        apply_case_to_current_line(text, "upper")
        return {"FINISHED"}


class SCREENWRITER_OT_lowercase_text(bpy.types.Operator):
    """Lowercase the current line of screenplay text."""
    bl_idname = "screenwriter.lowercase_text"
    bl_label = "Lowercase"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}
        fix_view_settings(context)
        apply_case_to_current_line(text, "lower")
        return {"FINISHED"}


class SCREENWRITER_OT_align_left_text(bpy.types.Operator):
    """Left align the current line of screenplay text."""
    bl_idname = "screenwriter.align_left_text"
    bl_label = "Left Align"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}
        fix_view_settings(context)
        apply_alignment_to_current_line(text, "left")
        return {"FINISHED"}


class SCREENWRITER_OT_align_center_text(bpy.types.Operator):
    """Center align the current line of screenplay text."""
    bl_idname = "screenwriter.align_center_text"
    bl_label = "Center Align"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}
        fix_view_settings(context)
        apply_alignment_to_current_line(text, "center")
        return {"FINISHED"}


class SCREENWRITER_OT_align_right_text(bpy.types.Operator):
    """Right align the current line of screenplay text."""
    bl_idname = "screenwriter.align_right_text"
    bl_label = "Right Align"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}
        fix_view_settings(context)
        apply_alignment_to_current_line(text, "right")
        return {"FINISHED"}


class SCREENWRITER_OT_format_dialogue(bpy.types.Operator):
    """Format current line as Dialogue"""
    bl_idname = "screenwriter.format_dialogue"
    bl_label = "Dialogue"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}

        fix_view_settings(context)
        line = get_current_line(text)
        indent = " " * 10
        content = indent + clean_text(line.body)
        set_line_text(text, content)
        return {"FINISHED"}


class SCREENWRITER_OT_format_parenthetical(bpy.types.Operator):
    """Format current line as Parenthetical"""
    bl_idname = "screenwriter.format_parenthetical"
    bl_label = "Parenthetical"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}

        fix_view_settings(context)
        line = get_current_line(text)
        content = clean_text(line.body)
        content = "(" + content + ")"
        indent = " " * 16
        set_line_text(text, indent + content)
        return {"FINISHED"}


class SCREENWRITER_OT_format_transition(bpy.types.Operator):
    """Format current line as Transition"""
    bl_idname = "screenwriter.format_transition"
    bl_label = "Transition"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        text = get_text_data(context)
        if not text:
            return {"CANCELLED"}

        fix_view_settings(context)
        line = get_current_line(text)
        indent = " " * 42
        content = indent + clean_text(line.body).upper()
        set_line_text(text, content)
        return {"FINISHED"}


classes = [
    SCREENWRITER_OT_format_header,
    SCREENWRITER_OT_format_action,
    SCREENWRITER_OT_format_character,
    SCREENWRITER_OT_uppercase_text,
    SCREENWRITER_OT_lowercase_text,
    SCREENWRITER_OT_align_left_text,
    SCREENWRITER_OT_align_center_text,
    SCREENWRITER_OT_align_right_text,
    SCREENWRITER_OT_format_dialogue,
    SCREENWRITER_OT_format_parenthetical,
    SCREENWRITER_OT_format_transition,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name="Text", space_type="TEXT_EDITOR")

        kmi = km.keymap_items.new("screenwriter.uppercase_text", "U", "PRESS", ctrl=True, shift=True)
        addon_keymaps.append((km, kmi))

        kmi = km.keymap_items.new("screenwriter.lowercase_text", "L", "PRESS", ctrl=True, shift=True)
        addon_keymaps.append((km, kmi))

        kmi = km.keymap_items.new("screenwriter.align_left_text", "L", "PRESS", ctrl=True, alt=True)
        addon_keymaps.append((km, kmi))

        kmi = km.keymap_items.new("screenwriter.align_center_text", "C", "PRESS", ctrl=True, alt=True)
        addon_keymaps.append((km, kmi))

        kmi = km.keymap_items.new("screenwriter.align_right_text", "R", "PRESS", ctrl=True, alt=True)
        addon_keymaps.append((km, kmi))

        kmi = km.keymap_items.new("screenwriter.format_fountain", "F", "PRESS", ctrl=True, alt=True)
        addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in reversed(addon_keymaps):
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
