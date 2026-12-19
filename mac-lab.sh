#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if ! docker info >/dev/null 2>&1; then
  echo "Запусти Docker Desktop и дождись готовности движка." >&2
  exit 1
fi
case "${1:-start}" in
  start)
    if [[ ! -f 3rdparty/ardupilot/Tools/autotest/sim_vehicle.py ||
          ! -f 3rdparty/ardupilot_gazebo/src/ArduPilotPlugin.cc ]]; then
      git submodule update --init --depth 1 3rdparty/ardupilot_gazebo 3rdparty/ardupilot
    fi
    docker compose up --build -d --wait --wait-timeout 120
    echo 'Открой http://127.0.0.1:6080/vnc.html?autoconnect=1&resize=scale'
    echo 'Дождись MANUAL> для ввода команд MAVProxy. Для остановки нажми Ctrl+C.'
    trap 'docker compose down' EXIT
    docker compose exec lab ./start-lab.sh gui:=false rviz:=true -- -N --vehicle-binary=/usr/local/bin/ardurover
    ;;
  arm)
    exec docker compose exec lab bash -c 'source install/setup.bash && exec ./arm-demo.py'
    ;;
  gazebo)
    exec docker compose exec lab bash -c 'export GZ_SIM_RESOURCE_PATH=/lab/install/basic_robot/share/basic_robot/models; exec gz sim -g'
    ;;
  stop)
    exec docker compose down
    ;;
  *)
    echo "Использование: $0 start|arm|gazebo|stop" >&2
    exit 2
    ;;
esac
