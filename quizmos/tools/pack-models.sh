#!/bin/sh
# Compresses the Blender models with meshopt (gltfpack); the game decodes them with three's MeshoptDecoder.
# Run after tools/blender/build_assets.py:  sh tools/pack-models.sh
set -e
cd "$(dirname "$0")/../assets/models"
for f in *.glb; do
  npx --yes gltfpack@0.22 -i "$f" -o "$f.tmp.glb" -cc -km -kn -vpf
  mv "$f.tmp.glb" "$f"
done
