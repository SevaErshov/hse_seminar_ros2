#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source install/setup.bash
plugins="$PWD/3rdparty/ardupilot_gazebo/build"
if [[ ! -f "$plugins/libArduPilotPlugin.so" ]]; then
  echo "Соберите ardupilot_gazebo по инструкции README.md" >&2
  exit 1
fi
export GZ_SIM_SYSTEM_PLUGIN_PATH="$plugins${GZ_SIM_SYSTEM_PLUGIN_PATH:+:$GZ_SIM_SYSTEM_PLUGIN_PATH}"
exec ros2 launch basic_robot mobile_arm.launch.py "$@"
