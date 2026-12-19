FROM ros:humble-ros-base-jammy
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
ARG DEBIAN_FRONTEND=noninteractive
ENV GZ_VERSION=harmonic
RUN curl -fsSL --retry 5 https://packages.osrfoundation.org/gazebo.gpg -o /usr/share/keyrings/osrf.gpg && \
    echo "deb [signed-by=/usr/share/keyrings/osrf.gpg] https://packages.osrfoundation.org/gazebo/ubuntu-stable jammy main" > /etc/apt/sources.list.d/gazebo.list && \
    apt-get -o Acquire::Retries=5 update && \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
      gz-sim8-cli gz-transport13-cli libgz-sim8-plugins libgz-physics7-dartsim \
      libgz-sim8-dev rapidjson-dev libopencv-dev libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev \
      ros-humble-ros-gzharmonic-bridge ros-humble-robot-state-publisher ros-humble-rviz2 \
      python3-pip python3-numpy python3-pil python3-lxml python3-psutil python3-serial \
      python3-pexpect python3-future python3-packaging python3-defusedxml \
      xvfb x11-utils openbox x11vnc novnc websockify fonts-dejavu-core libgl1-mesa-dri && \
    rm -rf /var/lib/apt/lists/*
RUN python3 -m pip install --no-cache-dir --retries 5 --no-deps MAVProxy==1.8.75 pymavlink fastcrc && \
    curl -fsSL --retry 5 https://firmware.ardupilot.org/Rover/stable/SITL_x86_64_linux_gnu/ardurover -o /usr/local/bin/ardurover && \
    chmod +x /usr/local/bin/ardurover && ardurover --help >/dev/null
WORKDIR /lab
COPY 3rdparty/ardupilot_gazebo/ 3rdparty/ardupilot_gazebo/
RUN cmake -S 3rdparty/ardupilot_gazebo -B 3rdparty/ardupilot_gazebo/build -DCMAKE_BUILD_TYPE=Release && \
    cmake --build 3rdparty/ardupilot_gazebo/build --target ArduPilotPlugin -j2
COPY 3rdparty/ardupilot/Rover/ 3rdparty/ardupilot/Rover/
COPY 3rdparty/ardupilot/Tools/autotest/ 3rdparty/ardupilot/Tools/autotest/
COPY src/basic_robot/ src/basic_robot/
RUN source /opt/ros/humble/setup.bash && \
    python3 src/basic_robot/scripts/check_model.py && \
    colcon build --base-paths src --packages-select basic_robot && \
    GZ_SIM_RESOURCE_PATH=/lab/install/basic_robot/share/basic_robot/models \
      gz sdf -k install/basic_robot/share/basic_robot/models/mobile_lab.sdf
COPY start-lab.sh sitl-start.sh gazebo-mobile-robot-start.sh arm-demo.py wildthumper.parm docker/display.sh ./
RUN chmod +x *.sh arm-demo.py 3rdparty/ardupilot/Tools/autotest/{sim_vehicle.py,run_in_terminal_window.sh} && \
    ./sitl-start.sh --help >/dev/null
ENV DISPLAY=:98 LIBGL_ALWAYS_SOFTWARE=1 QT_X11_NO_MITSHM=1
CMD ["./display.sh"]
