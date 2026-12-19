#!/usr/bin/env python3
"""Exercise all axes and verify measured feedback before advancing."""
import time

import rclpy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64

NAMES = ['arm_' + part + '_joint' for part in
         ('turret', 'shoulder', 'elbow', 'roll', 'wrist', 'tool')]


def main():
    rclpy.init()
    node = rclpy.create_node('arm_demo')
    pubs = [node.create_publisher(Float64, f'/arm/j{i}/cmd_pos', 1) for i in range(1, 7)]
    measured = {}

    def feedback(msg):
        measured.update(zip(msg.name, msg.position))

    node.create_subscription(JointState, '/joint_states', feedback, qos_profile_sensor_data)
    try:
        for goal in [(0.8, .65, -.8, .5, .45, 1.0),
                     (-.8, -.55, .9, -.6, -.35, -1.0), (0.,)*6]:
            print('Цель, рад:', goal, flush=True)
            measured.clear()
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                for pub, angle in zip(pubs, goal):
                    pub.publish(Float64(data=angle))
                end = time.monotonic() + .1
                while time.monotonic() < end:
                    rclpy.spin_once(node, timeout_sec=.05)
                if all(abs(measured.get(k, float('inf')) - v) < .04
                       for k, v in zip(NAMES, goal)):
                    print('Поза подтверждена')
                    break
            else:
                raise SystemExit(f'Нет подтверждения за 30 с. /joint_states: {measured}')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
