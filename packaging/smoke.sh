#!/bin/sh
# Start the given command on a virtual display; it must still run cleanly after 10 s.
log=$(mktemp)
code=0
dbus-run-session -- xvfb-run -a timeout 10 "$@" >"$log" 2>&1 || code=$?
cat "$log"
if [ "$code" -ne 124 ] || grep -q Traceback "$log"; then
	echo "Smoke test failed (exit $code)"
	exit 1
fi
echo "Smoke test passed"
