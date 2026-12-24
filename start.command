#!/bin/bash
# Double-click to run Beacon on this computer. Close the window to stop it.
cd "$(dirname "$0")/site" || exit 1
PY=$(command -v python3 || command -v python)
if [ -z "$PY" ]; then echo "Python 3 isn't installed. Get it from python.org, then try again."; read -r; exit 1; fi
P=8000
while nc -z 127.0.0.1 $P 2>/dev/null; do P=$((P+1)); done
echo "Beacon is running at http://localhost:$P"
echo "Keep this window open. Close it to stop the site."
(sleep 1; open "http://localhost:$P" 2>/dev/null || xdg-open "http://localhost:$P" 2>/dev/null) &
exec "$PY" -m http.server $P --bind 127.0.0.1
