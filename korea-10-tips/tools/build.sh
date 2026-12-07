#!/bin/bash
set -e
cd /home/user/japan-trip-/korea-10-tips
python3 -I /tmp/claude-0/s/106372746455/scratchpad/tools/gen.py
npx hyperframes media-treatment --project . --file index.html --selector 'video.day' --grading '{"intensity":0.85,"adjust":{"exposure":0.04,"contrast":0.12,"highlights":-0.2,"shadows":0.1,"whites":0.02,"blacks":-0.05,"temperature":0.05,"vibrance":0.08,"saturation":-0.03},"wheels":{"shadows":{"hue":205,"amount":0.07,"level":0},"highlights":{"hue":38,"amount":0.06,"level":0}},"details":{"vignette":0.12,"grain":0.04}}' --apply --json > /dev/null
npx hyperframes media-treatment --project . --file index.html --selector 'video.night' --grading '{"intensity":0.8,"adjust":{"exposure":0.08,"contrast":0.1,"highlights":-0.22,"shadows":0.14,"whites":0,"blacks":-0.04,"temperature":0.02,"vibrance":0.14,"saturation":0.02},"wheels":{"shadows":{"hue":215,"amount":0.08,"level":0},"highlights":{"hue":35,"amount":0.05,"level":0}},"details":{"vignette":0.1,"grain":0.04}}' --apply --json > /dev/null
grep -c data-color-grading index.html
