#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
mkdir -p kota-lumajang/out
sed -i "s|os.path.expanduser(\"~/workspace/lumajang\")|os.path.join(os.getcwd(), 'kota-lumajang', 'out')|" kota-lumajang/lumajang.py
blender -b --factory-startup --python-exit-code 1 -P kota-lumajang/lumajang.py
ls -lh kota-lumajang/out
