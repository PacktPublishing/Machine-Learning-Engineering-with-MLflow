#!/bin/bash
set -e

echo "Testing if workbench is installed in editable mode"
python -c "import workbench; assert 'site-packages' not in workbench.__file__, workbench.__file__; print(workbench.__file__)"

./wait-for-it.sh $1:$2 -t $3 -- \
    echo "Running pytest as $USER with uid $UID" && \
    pytest -vv "$(pwd)/docker"
