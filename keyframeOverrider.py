import bpy
from mathutils import Vector

# Define the armature and target bone name
armature_name = "male_skeleton"
target_bone_name = "Bip01 Prop1"  # Target bone to set to zero in all animations

# Actions to modify for additional bones
actions_to_modify_upper = ['jog upper', 'run upper', 'walk upper']
actions_to_modify_lower = ['jog lower', 'run lower', 'walk lower']

# Define the offset vector for the target bone's location
location_offset = Vector((0.0, 3.6, 0.0))  # Adjust as needed

# Get the armature object
armature = bpy.data.objects.get(armature_name)
if not armature or armature.type != 'ARMATURE':
    raise ValueError(f"Armature '{armature_name}' not found or is not of type ARMATURE.")

# Get all bones in the armature
all_bone_names = [bone.name for bone in armature.pose.bones]

# Set the target bone's location and rotation to zero in all animations
if armature.animation_data and armature.animation_data.nla_tracks:
    for nla_track in armature.animation_data.nla_tracks:
        for nla_strip in nla_track.strips:
            action = nla_strip.action

            if action:
                print(f"Setting target bone '{target_bone_name}' to zero in action: {action.name}")

                location_data_path = f'pose.bones["{target_bone_name}"].location'
                rotation_data_path = f'pose.bones["{target_bone_name}"].rotation_quaternion'

                # Set location and rotation to zero
                for fcurve in action.fcurves:
                    if fcurve.data_path == location_data_path or fcurve.data_path == rotation_data_path:
                        for keyframe_point in fcurve.keyframe_points:
                            keyframe_point.co[1] = 0.0

                # Apply location offset
                for fcurve in action.fcurves:
                    if fcurve.data_path == location_data_path:
                        for keyframe_point in fcurve.keyframe_points:
                            keyframe_point.co[1] += location_offset[fcurve.array_index]

# Delete all keyframes for additional bones in specific actions
def delete_keyframes_for_actions(actions, bone_names):
    for action_name in actions:
        if action_name in bpy.data.actions:
            action = bpy.data.actions[action_name]
            print(f"Modifying bones in action: {action.name}")

            for bone_name in bone_names:
                action.fcurves.update()
                fcurves_to_remove = [
                    fcurve for fcurve in action.fcurves
                    if fcurve.data_path.startswith(f'pose.bones["{bone_name}"]')
                ]
                for fcurve in fcurves_to_remove:
                    action.fcurves.remove(fcurve)
                    print(f"  Deleted FCurve for bone '{bone_name}' in action '{action_name}'")

delete_keyframes_for_actions(actions_to_modify_upper, all_bone_names)
delete_keyframes_for_actions(actions_to_modify_lower, all_bone_names)

# Add keyframes for all bones across all frames in every action
def insert_keyframes_for_all_frames(action, bone_names, frame_range):
    for bone_name in bone_names:
        location_path = f'pose.bones["{bone_name}"].location'
        rotation_path = f'pose.bones["{bone_name}"].rotation_quaternion'

        for frame in range(frame_range[0], frame_range[1] + 1):
            for path in [location_path, rotation_path]:
                armature.keyframe_insert(path, frame=frame, group=bone_name)
                print(f"Inserted keyframe for '{bone_name}' at frame {frame} in action '{action.name}'")

# Insert keyframes for all bones in every action
for action in bpy.data.actions:
    frame_range = (int(action.frame_range[0]), int(action.frame_range[1]))
    insert_keyframes_for_all_frames(action, all_bone_names, frame_range)

# Refresh the scene to update changes
bpy.context.scene.frame_set(bpy.context.scene.frame_current)
print("All modifications and keyframes applied.")
