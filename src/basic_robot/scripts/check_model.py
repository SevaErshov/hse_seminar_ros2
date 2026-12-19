"""Offline regression checks for the combined model. Run with Python 3.10+."""
from math import isclose, cos, hypot
import unittest

from mobile_model import ARM, BASE, build, rviz_robot


class RobotTest(unittest.TestCase):
    def setUp(self):
        self.model = build().find('model')
        self.robot = rviz_robot(self.model)

    def test_tree(self):
        links = {e.get('name') for e in self.model.findall('link')}
        self.assertEqual(links, {e.get('name') for e in self.robot.findall('link')})
        reached = {'base_link'}
        for j in self.model.findall('joint'):
            parent, child = j.findtext('parent'), j.findtext('child')
            self.assertIn(parent, reached)
            self.assertNotIn(child, reached)
            reached.add(child)
            u = self.robot.find(f"joint[@name='{j.get('name')}']")
            self.assertEqual(u.find('child').get('link'), child)
            self.assertEqual(u.find('parent').get('link'), parent)
            if j.find('pose') is not None:
                self.assertEqual(j.find('pose').get('relative_to'), parent)
                xyz = ' '.join(j.findtext('pose').split()[:3])
                self.assertEqual(u.find('origin').get('xyz'), xyz)
                pose = self.model.find(f"link[@name='{child}']/pose")
                self.assertEqual(pose.get('relative_to'), j.get('name'))
                self.assertEqual(list(map(float, pose.text.split())), [0]*6)
            if j.get('type') != 'fixed':
                self.assertEqual(u.find('axis').get('xyz'), j.findtext('axis/xyz'))
        self.assertEqual(links, reached)
        for mesh in self.robot.iter('mesh'):
            path = BASE.parents[2] / mesh.get('filename').removeprefix('package://basic_robot/')
            self.assertTrue(path.is_file(), path)

    def test_channels(self):
        autopilot = self.model.find("plugin[@name='ArduPilotPlugin']")
        controls = autopilot.findall('control')
        self.assertEqual(len(controls), 6)
        wheel = {c.findtext('jointName') for c in controls}
        for c in controls:
            side = 'left' if c.get('channel') == '0' else 'right'
            self.assertIn(c.get('channel'), ('0', '2'))
            self.assertTrue(c.findtext('jointName').endswith(f'_{side}_wheel_joint'))
        imu = self.model.find(".//sensor[@type='imu']")
        self.assertEqual(autopilot.findtext('imuName'), imu.get('name'))
        continuous = self.robot.findall("joint[@type='continuous']")
        self.assertEqual(wheel, {j.get('name') for j in continuous})
        self.assertEqual(len(wheel), 6)
        name = 'gz::sim::systems::JointPositionController'
        controllers = self.model.findall(f"plugin[@name='{name}']")
        self.assertEqual(len(controllers), 6)
        commands = {c.findtext('topic'): c.findtext('joint_name') for c in controllers}
        for i, (name, axis, limit, *_) in enumerate(ARM[1:], 1):
            joint = commands[f'/arm/j{i}/cmd_pos']
            self.assertEqual(joint, f'arm_{name}_joint')
            spec = self.robot.find(f"joint[@name='{joint}']")
            self.assertEqual(spec.find('axis').get('xyz'), axis)
            self.assertEqual(float(spec.find('limit').get('upper')), limit)
            self.assertEqual(float(spec.find('limit').get('lower')), -limit)

    def test_mount_and_resources(self):
        for elem in self.model.iter():
            if elem.text and elem.text.startswith('model://'):
                path = BASE.parents[1] / elem.text.removeprefix('model://')
                self.assertTrue(path.is_file(), path)
        mount = self.model.find("link[@name='arm_mount']/collision")
        x, y, z = map(float, mount.findtext('geometry/box/size').split())
        cx, cy, cz, *_ = map(float, mount.findtext('pose').split())
        self.assertAlmostEqual(cz - z/2, 0)
        deck = self.model.find("link[@name='top_chassis_link']/collision")
        dx, dy, _ = map(float, deck.findtext('geometry/box/size').split())
        self.assertLessEqual(abs(cx) + x/2, dx/2)
        self.assertLessEqual(abs(cy) + y/2, dy/2)

    def test_physics(self):
        total = 0
        for inertia in self.model.iter('inertial'):
            mass = float(inertia.findtext('mass'))
            self.assertGreater(mass, 0)
            total += mass
            diag = [float(inertia.findtext('inertia/i' + a*2)) for a in 'xyz']
            self.assertGreater(min(diag), 0)
            self.assertLess(2*max(diag), sum(diag))
            for key in ('ixy', 'ixz', 'iyz'):
                self.assertAlmostEqual(float(inertia.findtext('inertia/' + key)), 0, places=12)
        self.assertEqual(len(list(self.model.iter('inertial'))), len(self.model.findall('link')))
        mount = self.model.find("joint[@name='arm_mount_joint']")
        self.assertEqual(mount.get('type'), 'fixed')
        self.assertEqual(mount.findtext('parent'), 'top_chassis_link')
        size = self.model.findtext("link[@name='top_chassis_link']/collision/geometry/box/size")
        height = float(mount.findtext('pose').split()[2])
        self.assertTrue(isclose(float(size.split()[2])/2, height))
        # Conservative radial bound on added arm moment; symmetric chassis at rest.
        reach = moment = tilt = z = 0
        for _, axis, limit, length, x, y, mass in ARM:
            if axis == '0 1 0':
                tilt += limit
            next_z = z + length*cos(tilt)
            self.assertGreaterEqual(min(z, next_z) - (hypot(x, y)/2 if tilt else 0), 0)
            z = next_z
            moment += (reach + length/2)*mass
            reach += length
        print(f'{total:.3f} kg, arm contribution to horizontal COM <= {moment/total:.4f} m')
        self.assertLess(moment/total, .12)


if __name__ == '__main__':
    unittest.main()
