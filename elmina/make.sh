#!/bin/sh
# Rebuild model B and walk it. Run from the castle folder.
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
"$B" -b --factory-startup --python-exit-code 1 -P elmina/build.py 2>&1 | grep -E 'Error|Traceback|line |objects|Saved'
"$B" -b elmina/elmina.blend --python-exit-code 1 -P elmina/route_check.py 2>&1 | grep -E 'REACHED|Error|Traceback|line '
