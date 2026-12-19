#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
mkdir -p sitl
cd sitl
exec ../3rdparty/ardupilot/Tools/autotest/sim_vehicle.py -v Rover --model JSON \
  --aircraft wildthumper --add-param-file=../wildthumper.parm \
  --out 127.0.0.1:14550 --out 127.0.0.1:14551 "$@"
