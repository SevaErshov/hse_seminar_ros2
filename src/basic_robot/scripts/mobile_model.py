"""Build Gazebo SDF and matching RViz kinematics from the teaching rover."""
from pathlib import Path
import math
import sys
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1] / 'models/wildthumper/model.sdf'
# name, axis, symmetric limit (rad), length, width, depth (m), mass (kg)
ARM = [
    ('mount', None, 0, .036, .09, .09, .12),
    ('turret', '0 0 1', 2.8, .055, .052, .052, .09),
    ('shoulder', '0 1 0', .85, .135, .032, .036, .10),
    ('elbow', '0 1 0', 1.05, .115, .030, .032, .08),
    ('roll', '0 0 1', 2.8, .045, .026, .026, .04),
    ('wrist', '0 1 0', .75, .045, .024, .024, .03),
    ('tool', '0 0 1', 3.0, .038, .046, .016, .02),
]


def put(parent, tag, value, **attrs):
    ET.SubElement(parent, tag, **attrs).text = str(value)


def box_inertia(link, mass, x, y, z, center):
    inertial = ET.SubElement(link, 'inertial')
    put(inertial, 'pose', center)
    put(inertial, 'mass', mass)
    tensor = ET.SubElement(inertial, 'inertia')
    for key, a, b in [('ixx', y, z), ('iyy', x, z), ('izz', x, y)]:
        put(tensor, key, mass * (a*a + b*b) / 12)
    for key in ('ixy', 'ixz', 'iyz'):
        put(tensor, key, 0)


def build():
    root = ET.parse(BASE).getroot()
    model = root.find('model')
    # Replace the dummy 1 mm body with a low, central electronics mass.
    base = model.find("link[@name='base_link']")
    for item in list(base):
        base.remove(item)
    box_inertia(base, .35, .065, .10, .035, '0 0 -0.02 0 0 0')
    imu = model.find("joint[child='imu_link']")
    imu.set('type', 'fixed')
    imu.remove(imu.find('axis'))
    parent, height = 'top_chassis_link', .0125
    for i, (name, axis, angle, length, x, y, mass) in enumerate(ARM):
        child = 'arm_' + name
        joint = child + '_joint'
        j = ET.SubElement(model, 'joint', name=joint, type='revolute' if axis else 'fixed')
        put(j, 'parent', parent)
        put(j, 'child', child)
        put(j, 'pose', f'0 0 {height} 0 0 0', relative_to=parent)
        if axis:
            a = ET.SubElement(j, 'axis')
            put(a, 'xyz', axis)
            limit = ET.SubElement(a, 'limit')
            for key, value in dict(lower=-angle, upper=angle, effort=4, velocity=1).items():
                put(limit, key, value)
            put(ET.SubElement(a, 'dynamics'), 'damping', .005)
            plugin = ET.SubElement(model, 'plugin',
                                   filename='gz-sim-joint-position-controller-system',
                                   name='gz::sim::systems::JointPositionController')
            put(plugin, 'joint_name', joint)
            put(plugin, 'topic', f'/arm/j{i}/cmd_pos')
            put(plugin, 'use_velocity_commands', 'true')
            put(plugin, 'cmd_max', .8)
            put(plugin, 'cmd_min', -.8)
        link = ET.SubElement(model, 'link', name=child)
        put(link, 'pose', '0 0 0 0 0 0', relative_to=joint)
        center = f'0 0 {length/2} 0 0 0'
        box_inertia(link, mass, x, y, length, center)
        for tag in ('collision', 'visual'):
            part = ET.SubElement(link, tag, name=child + '_' + tag)
            put(part, 'pose', center)
            box = ET.SubElement(ET.SubElement(part, 'geometry'), 'box')
            # Leave clearance for the bearing at each articulated end.
            span = length - .026 if tag == 'collision' and i else length
            put(box, 'size', f'{x} {y} {span}')
        material = ET.SubElement(part, 'material')
        color = '0.95 0.36 0.06 1' if i in (2, 3, 5) else '0.12 0.21 0.29 1'
        for key in ('ambient', 'diffuse'):
            put(material, key, color)
        parent, height = child, length
    return root


def origin(src, dst):
    pose = src.find('pose')
    if pose is not None:
        values = pose.text.split()
        angles = values[3:]
        if pose.get('degrees') == 'true':
            angles = [str(math.radians(float(v))) for v in angles]
        ET.SubElement(dst, 'origin', xyz=' '.join(values[:3]), rpy=' '.join(angles))


def rviz_robot(model):
    """Convert parent-relative joints with coincident child frames to URDF."""
    robot = ET.Element('robot', name='wildthumper')
    for src in model.findall('link'):
        link = ET.SubElement(robot, 'link', name=src.get('name'))
        for visual in src.findall('visual'):
            dst = ET.SubElement(link, 'visual')
            origin(visual, dst)
            geom = ET.SubElement(dst, 'geometry')
            mesh = visual.find('geometry/mesh')
            if mesh is not None:
                uri = mesh.findtext('uri').replace('model://', 'package://basic_robot/models/')
                ET.SubElement(geom, 'mesh', filename=uri, scale=mesh.findtext('scale', '1 1 1'))
            else:
                ET.SubElement(geom, 'box', size=visual.findtext('geometry/box/size'))
                mat = ET.SubElement(dst, 'material', name=link.get('name') + '_color')
                ET.SubElement(mat, 'color', rgba=visual.findtext('material/diffuse'))
    for src in model.findall('joint'):
        kind = 'continuous' if src.get('name').endswith('_wheel_joint') else src.get('type')
        dst = ET.SubElement(robot, 'joint', name=src.get('name'), type=kind)
        for role in ('parent', 'child'):
            ET.SubElement(dst, role, link=src.findtext(role))
        origin(src, dst)
        if kind != 'fixed':
            ET.SubElement(dst, 'axis', xyz=src.findtext('axis/xyz'))
            if kind == 'revolute':
                ET.SubElement(dst, 'limit', **{e.tag: e.text for e in src.find('axis/limit')})
    return robot


if __name__ == '__main__':
    out = Path(sys.argv[1])
    sdf = build()
    for ext, tree in [('sdf', sdf), ('urdf', rviz_robot(sdf.find('model')))]:
        ET.indent(tree)
        ET.ElementTree(tree).write(out / ('mobile.' + ext), encoding='utf-8')
    world = ET.parse(BASE.parents[2] / 'worlds/lab.sdf')
    rover = sdf.find('model')
    put(rover, 'pose', '0 0 0.105 0 0 0')
    world.find('world').append(rover)
    ET.indent(world)
    world.write(out / 'mobile_lab.sdf', encoding='utf-8')
