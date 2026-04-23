#!/usr/bin/bash

set -e

rm -rf output
python src/main.py $@
cd output/random_drop && 7z a -tzip ../random_drop.zip .
