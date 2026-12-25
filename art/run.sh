#!/bin/sh
# run.sh script.py args...: runs a script inside Blender without its chatter.
"${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}" -b --python "$(dirname "$0")/$1" -- "${@:2}" 2>&1 | grep -v "Deprecat\|^Fra:\|expected to be removed\|use_nodes\|^Blender \|^Saved\|^ *Time:\|^$\|bpy.context.scene.world\|w=bpy.data.worlds"
