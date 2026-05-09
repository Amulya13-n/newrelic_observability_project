#!/usr/bin/env bash
set -euo pipefail

OUTPUT="artifact.zip"

rm -rf build
mkdir -p build

pip install -r lambda/requirements.txt -t build

cp lambda/*.py build/

cd build
zip -r ../$OUTPUT .