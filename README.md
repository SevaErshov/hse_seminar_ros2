# Wild Thumper с манипулятором

Нужны Git, Bash и запущенный Docker с Compose v2 и поддержкой `linux/amd64`.
Откройте два терминала в корне репозитория. При первом запуске нужен интернет.

## Запуск

**Терминал 1** — запустите симуляцию и оставьте MAVProxy открытым.

```bash
bash mac-lab.sh start
```

Когда в терминале появится ссылка, откройте [виртуальный экран](http://127.0.0.1:6080/vnc.html?autoconnect=1&resize=scale).

**Терминал 2** — запустите Gazebo на том же экране, что и RViz2.

```bash
docker compose exec -d lab bash -c '
  export GZ_SIM_RESOURCE_PATH="$PWD/install/basic_robot/share/basic_robot/models"
  export XDG_RUNTIME_DIR=/tmp/runtime-root QT_NO_GLIB=1 QT_ACCESSIBILITY=0
  exec dbus-run-session -- gz sim -g'
```

## Проверка

**Терминал 1** — дождитесь `MANUAL>` и готовности EKF. Вводите команды в MAVProxy по одной.

```text
mode MANUAL
rc 1 1500
rc 3 1500
arm throttle
```

После сообщения `ARMED` введите `rc 3 1550`. Платформа поедет вперёд.

**Терминал 2** — пока платформа едет, запустите управление манипулятором через ROS 2.

```bash
bash mac-lab.sh arm
```

В Gazebo платформа должна ехать, пока рука меняет позы. В RViz2 проверьте движение звеньев и осей TF.
Скрипт сверяет углы всех шести суставов с `/joint_states` и трижды выводит `Поза подтверждена`.

## Остановка

В MAVProxy введите `rc 3 1500`, дождитесь остановки и выполните `disarm`.
Нажмите `Ctrl+C` в первом терминале.
