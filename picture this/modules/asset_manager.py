"""Helpers for turning a Fountain screenplay into simple Blender scene assets.

This module is a teaching-focused example of how a Blender add-on can:
1. Read text from the Text Editor.
2. Parse screenplay structure from Fountain syntax.
3. Create Blender objects such as characters, props, and cameras.

New Python learners can read this file from top to bottom to see how a small
add-on grows from simple helpers into a full operator.
"""

import math
import re

import bpy
from mathutils import Vector

from .. import fountain_io


# A small list of words that can suggest a prop is mentioned in action text.
# We use a set because membership checks are fast and simple to read.
PROP_KEYWORDS = {
    "chair",
    "table",
    "desk",
    "lamp",
    "phone",
    "book",
    "cup",
    "coffee",
    "car",
    "bag",
    "suitcase",
    "knife",
    "gun",
    "plant",
    "window",
    "door",
    "tv",
    "monitor",
    "computer",
    "sofa",
    "couch",
    "clock",
    "painting",
    "box",
    "key",
    "piano",
    "fridge",
    "umbrella",
    "mirror",
}


CHARACTER_COLORS = [
    (0.15, 0.35, 0.95, 1.0),
    (0.12, 0.58, 0.95, 1.0),
    (0.20, 0.60, 0.95, 1.0),
    (0.95, 0.82, 0.15, 1.0),
    (0.95, 0.70, 0.16, 1.0),
    (0.90, 0.86, 0.30, 1.0),
]

PROP_COLORS = [
    (0.95, 0.24, 0.42, 1.0),
    (0.95, 0.40, 0.62, 1.0),
    (0.92, 0.18, 0.32, 1.0),
]


def get_active_text(context):
    """Return the preferred Fountain text block for asset generation.

    The add-on now prefers imported, file-backed Fountain text over any live
    Blender Text Editor buffer, which is less stable for writing and editing.
    """
    return fountain_io.get_preferred_text(context, getattr(context, "edit_text", None))


def sanitize_name(value):
    """Convert a script label into a Blender-safe object name.

    Blender object names have limits, and they cannot contain many characters.
    This helper removes whitespace and punctuation, then trims the name to a safe
    length.
    """
    name = re.sub(r"\s+", " ", value or "").strip()
    name = re.sub(r"[^0-9A-Za-z._-]+", "_", name).strip("_")
    return name[:63] or "asset"


def unique_name(base_name, existing_names):
    """Create a unique Blender-friendly name that does not collide.

    Blender will complain if two objects share the same name. This helper checks
    a set of existing names and adds a numeric suffix when needed.
    """
    candidate = sanitize_name(base_name)
    if candidate not in existing_names:
        existing_names.add(candidate)
        return candidate

    suffix = 1
    while True:
        alt = f"{candidate}_{suffix}"
        if alt not in existing_names:
            existing_names.add(alt)
            return alt
        suffix += 1


def dedupe(items):
    """Remove repeated values while preserving the original order.

    This is useful when a script contains the same character or prop multiple
    times. We keep the first version and drop later duplicates.
    """
    seen = set()
    result = []
    for item in items:
        if not item:
            continue
        key = item.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(item)
    return result


def parse_script_assets(raw_content):
    """Turn script text into a simple list of characters and props.

    The Fountain parser already separates the screenplay into different element
    types such as CHARACTER and ACTION. We convert those into two plain Python
    lists that are easier to work with.
    """
    elements = fountain_io.parse_fountain_elements(raw_content)
    characters = []
    props = []

    for element_type, content in elements:
        if element_type == "CHARACTER":
            characters.append(content.strip())
        elif element_type == "ACTION":
            for prop in extract_props(content):
                props.append(prop)

    return dedupe(characters), dedupe(props)


def extract_props(action_text):
    text = (action_text or "").strip()
    if not text:
        return []

    normalized = text.lower()
    matches = []
    for keyword in sorted(PROP_KEYWORDS):
        if keyword in normalized:
            matches.append(keyword.title())

    if matches:
        return dedupe(matches)

    tokens = re.split(r"[^a-z0-9]+", normalized)
    for token in tokens:
        if token in PROP_KEYWORDS:
            matches.append(token.title())

    return dedupe(matches)


def ensure_collection(parent_collection, name):
    """Create a Blender collection if it does not already exist.

    Collections are Blender's way of organizing objects. Think of them as folders
    inside the scene. We link the new collection under the parent collection so
    the hierarchy stays clean.
    """
    collection = bpy.data.collections.get(name)
    if collection is None:
        collection = bpy.data.collections.new(name)
    if parent_collection.children.get(collection.name) is None:
        parent_collection.children.link(collection)
    return collection


def ensure_material(name, color):
    """Create a simple material with a Principled shader.

    Blender materials can use shader nodes. In this example, we create a very
    simple node-based material that sets a base color and a matte-ish roughness.
    This is a good introduction to working with shader nodes from Python.
    """
    material = bpy.data.materials.get(name)
    if material is None:
        material = bpy.data.materials.new(name)

    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()

    output_node = nodes.new(type="ShaderNodeOutputMaterial")
    shader_node = nodes.new(type="ShaderNodeBsdfPrincipled")
    material.node_tree.links.new(shader_node.outputs["BSDF"], output_node.inputs["Surface"])

    shader_node.inputs["Base Color"].default_value = color
    shader_node.inputs["Roughness"].default_value = 0.95
    shader_node.inputs["Metallic"].default_value = 0.0

    specular_input = shader_node.inputs.get("Specular")
    if specular_input is not None:
        specular_input.default_value = 0.1
    else:
        specular_iors_input = shader_node.inputs.get("Specular IOR Level")
        if specular_iors_input is not None:
            specular_iors_input.default_value = 0.1

    return material


def create_pill_mesh(name, radius=0.25, height=1.0, segments=16):
    """Create a simple capsule-like mesh for characters.

    A pill shape is easy to build from a circle of vertices that is duplicated at
    the top and bottom. This is a beginner-friendly way to learn how Blender
    meshes are defined from raw vertex and face data.
    """
    mesh = bpy.data.meshes.new(name)
    vertices = []
    faces = []

    half_height = height / 2.0
    for index in range(segments):
        angle = (2.0 * math.pi * index) / segments
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        vertices.append((x, y, half_height))
        vertices.append((x, y, -half_height))

    for index in range(segments):
        top_a = index * 2
        top_b = ((index + 1) % segments) * 2
        bottom_a = top_a + 1
        bottom_b = top_b + 1
        faces.append((top_a, top_b, bottom_b, bottom_a))

    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    return mesh


def create_box_mesh(name, size_x=0.35, size_y=0.35, size_z=0.35):
    """Create a simple box mesh for props.

    This is a very small procedural mesh. It teaches the basic pattern of:
    1. Create vertices.
    2. Define faces from those vertices.
    3. Build the mesh data.
    """
    mesh = bpy.data.meshes.new(name)
    size_x /= 2.0
    size_y /= 2.0
    size_z /= 2.0

    vertices = [
        (-size_x, -size_y, -size_z),
        (size_x, -size_y, -size_z),
        (size_x, size_y, -size_z),
        (-size_x, size_y, -size_z),
        (-size_x, -size_y, size_z),
        (size_x, -size_y, size_z),
        (size_x, size_y, size_z),
        (-size_x, size_y, size_z),
    ]
    faces = [
        (0, 1, 2, 3),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    return mesh


def create_plane_mesh(name, size=10.0):
    """Create a simple ground plane for the scene."""
    mesh = bpy.data.meshes.new(name)
    half_size = size / 2.0
    vertices = [
        (-half_size, -half_size, 0.0),
        (half_size, -half_size, 0.0),
        (half_size, half_size, 0.0),
        (-half_size, half_size, 0.0),
    ]
    faces = [(0, 1, 2, 3)]
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    return mesh


def create_asset_object(collection, base_name, mesh, material, location):
    """Create a Blender object and place it in the requested collection.

    This is the bridge between raw mesh data and visible objects in the scene.
    The object is given a unique name, a location, a material, and then linked
    into the chosen collection.
    """
    object_name = unique_name(base_name, {obj.name for obj in bpy.data.objects})
    obj = bpy.data.objects.new(object_name, mesh)
    obj.location = location
    obj.data.materials.append(material)
    collection.objects.link(obj)
    return obj


class SCREENWRITER_OT_spawn_script_assets(bpy.types.Operator):
    """Create character and prop objects from a Fountain script.

    This operator is the main entry point for the feature. It looks at the active
    text block, parses the screenplay, and turns the results into Blender objects.
    """
    bl_idname = "screenwriter.spawn_script_assets"
    bl_label = "Spawn Script Assets"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        """The main workflow for the operator.

        This method is the heart of the add-on. It follows a simple pipeline:
        1. Read the active text block.
        2. Parse characters and props from the script.
        3. Build Blender collections for the generated assets.
        4. Create geometry and materials.
        5. Add cameras and set one as the active scene camera.
        """
        text = get_active_text(context)
        if not text:
            self.report({"ERROR"}, "No active text block found.")
            return {"CANCELLED"}

        # Pull the raw text from the Blender Text datablock.
        raw_content = text.as_string()
        characters, props = parse_script_assets(raw_content)

        # If the script did not yield anything useful, stop early.
        if not characters and not props:
            self.report({"WARNING"}, "No characters or props were detected from the Fountain text.")
            return {"CANCELLED"}

        # Create a small hierarchy of collections for organization.
        root_collection = context.scene.collection
        script_name = sanitize_name(text.name.rsplit(".fountain", 1)[0] if text.name.lower().endswith(".fountain") else text.name)
        asset_collection = ensure_collection(root_collection, f"{script_name}_Assets")
        character_collection = ensure_collection(asset_collection, "Characters")
        prop_collection = ensure_collection(asset_collection, "Props")
        camera_collection = ensure_collection(asset_collection, "Cameras")

        # Arrange objects on the X-axis so they appear in a clean row.
        total_assets = len(characters) + len(props)
        spacing = 1.5
        start_x = -((total_assets - 1) * spacing) / 2.0

        # Create reusable materials for the characters and props.
        character_materials = [
            ensure_material("Screenwriter_Character_Blue", CHARACTER_COLORS[0]),
            ensure_material("Screenwriter_Character_Cyan", CHARACTER_COLORS[1]),
            ensure_material("Screenwriter_Character_Amber", CHARACTER_COLORS[3]),
        ]
        prop_materials = [
            ensure_material("Screenwriter_Prop_Red", PROP_COLORS[0]),
            ensure_material("Screenwriter_Prop_Pink", PROP_COLORS[1]),
        ]

        # Create one pill-like object per character.
        for index, character_name in enumerate(characters):
            mesh = create_pill_mesh(f"{sanitize_name(character_name)}_Mesh")
            material = character_materials[index % len(character_materials)]
            location = (start_x + index * spacing, 0.0, 0.5)
            create_asset_object(character_collection, character_name, mesh, material, location)

        # Props start after the last character so the line stays readable.
        prop_start = start_x + max(0, len(characters) - 1) * spacing
        for index, prop_name in enumerate(props):
            mesh = create_box_mesh(f"{sanitize_name(prop_name)}_Mesh")
            material = prop_materials[index % len(prop_materials)]
            location = (prop_start + index * spacing, 0.0, 0.25)
            create_asset_object(prop_collection, prop_name, mesh, material, location)

        # Add a simple ground plane so the generated assets sit on a visible surface.
        ground_mesh = create_plane_mesh(f"{script_name}_Ground")
        ground_material = ensure_material(f"{script_name}_Ground_Material", (0.22, 0.20, 0.18, 1.0))
        ground_obj = create_asset_object(asset_collection, f"{script_name}_Ground", ground_mesh, ground_material, (0.0, 0.0, 0.0))
        ground_obj.scale = (1.0, 1.0, 1.0)

        # Create the requested camera set with focal lengths from 24mm to 200mm.
        focal_lengths = [24, 35, 50, 85, 135, 200]
        camera_positions = [
            (-2.5, -4.0, 1.0),
            (-1.2, -4.0, 1.0),
            (0.0, -4.0, 1.0),
            (1.2, -4.0, 1.0),
            (2.5, -4.0, 1.0),
            (3.8, -4.0, 1.0),
        ]
        target_point = Vector((0.0, 0.0, 0.5))
        for index, focal_length in enumerate(focal_lengths):
            camera_data = bpy.data.cameras.new(name=f"Camera_{focal_length}mm")
            camera_obj = bpy.data.objects.new(f"CAM_{focal_length}mm", camera_data)
            camera_obj.location = camera_positions[index]
            camera_obj.rotation_mode = "QUATERNION"
            camera_obj.rotation_quaternion.identity()
            camera_obj.data.lens = focal_length
            camera_obj.data.sensor_fit = "HORIZONTAL"
            camera_collection.objects.link(camera_obj)

            # Point each camera toward the center of the asset row.
            direction = target_point - Vector(camera_obj.location)
            if direction.length != 0.0:
                camera_obj.rotation_quaternion = direction.to_track_quat("-Z", "Y")

        # Add a simple sun-like light in the same collection as the cameras.
        try:
            light_data = bpy.data.lights.new(name="Screenwriter_Daylight", type="SUN")
        except TypeError:
            light_data = bpy.data.lights.new(name="Screenwriter_Daylight")
            light_data.type = "SUN"
        except Exception:
            light_data = bpy.data.lights.new(name="Screenwriter_Daylight")
            if getattr(light_data, "type", None) != "SUN":
                light_data.type = "SUN"

        light_obj = bpy.data.objects.new("Screenwriter_Daylight", light_data)
        light_obj.location = (0.0, -4.0, 4.0)
        light_obj.rotation_mode = "XYZ"
        light_obj.rotation_euler = (1.1, 0.0, 0.0)
        light_data.energy = 3.0
        light_data.use_shadow = False
        light_data.use_specular = False
        camera_collection.objects.link(light_obj)

        # Give the scene a soft daylight-looking world background.
        world = bpy.context.scene.world
        if world is None:
            world = bpy.data.worlds.new("Screenwriter_World")
            bpy.context.scene.world = world

        world.use_nodes = True
        nodes = world.node_tree.nodes
        nodes.clear()

        output_node = nodes.new(type="ShaderNodeOutputWorld")
        background_node = nodes.new(type="ShaderNodeBackground")
        world.node_tree.links.new(background_node.outputs["Background"], output_node.inputs["Surface"])

        # A pale blue-gray color gives a daylight feel without being too harsh.
        background_node.inputs["Color"].default_value = (0.72, 0.82, 0.92, 1.0)
        background_node.inputs["Strength"].default_value = 0.8

        # Make the first camera active if the scene does not already have one.
        if not context.scene.camera:
            context.scene.camera = camera_collection.objects[0] if camera_collection.objects else None

        self.report(
            {"INFO"},
            f"Spawned {len(characters)} characters, {len(props)} props, 6 cameras, a light, and a daylight world in {asset_collection.name}.",
        )
        return {"FINISHED"}


classes = [SCREENWRITER_OT_spawn_script_assets]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
