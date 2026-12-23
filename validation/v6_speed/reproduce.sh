#!/bin/sh
# Run in the extracted directory. The archived results remain untouched.
set -eu
PYTHON=${PYTHON:-python3}
CXX=${CXX:-clang++}
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c frozen.sha
shasum -a 256 -c methods.sha
shasum -a 256 -c evidence.sha
dest=$(mktemp -d "$PWD/replication.XXXXXXXX")
echo "Writing to $dest"
cp -R input "$dest/"
cp *.cpp *.hpp *.py "$dest/"
mkdir "$dest/results"
if [ "${1:-check}" = run ]; then
 cd "$dest"
 for task in full_scan compare general general_batch; do
  "$CXX" -O3 -std=c++17 "$task.cpp" -o "$task"
 done
 ./full_scan < input/new.txt > results/scan.csv
 ./compare
 ./general
 ./general_batch
else
 cp results/*.csv results/paths.txt "$dest/results/"
 cd "$dest"
fi
"$PYTHON" check.py
"$PYTHON" summarize.py > results/details.txt
echo "Verified. Read $dest/results/details.txt"
