#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

# Arguments after -- go to sim_vehicle.py, the rest to ros2 launch.
launch_args=()
while (( $# )); do
  if [[ $1 == -- ]]; then shift; break; fi
  launch_args+=("$1")
  shift
done
if ! gz --commands | grep -qw topic; then
  echo "Команда gz topic недоступна. Установите gz-transport13-cli." >&2
  exit 1
fi

# Keep the foreground terminal for interactive MAVProxy.
setsid ./gazebo-mobile-robot-start.sh "${launch_args[@]}" &
sim=$!
cleanup() {
  kill -TERM -- "-$sim" 2>/dev/null || true
  wait "$sim" 2>/dev/null || true
}
trap cleanup EXIT
for attempt in {1..60}; do
  kill -0 "$sim" || exit 1
  if gz topic -l | grep -qx /joint_states; then
    ./sitl-start.sh "$@"
    exit 0
  fi
  sleep 1
done
echo "Gazebo не опубликовал /joint_states. Проверьте вывод запуска." >&2
exit 1
