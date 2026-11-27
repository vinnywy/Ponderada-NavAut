from setuptools import find_packages, setup

package_name = 'nav_autonoma'
setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Estudante',
    maintainer_email='estudante@example.com',
    description='Navegação e mapeamento do labirinto Culling Games.',
    license='MIT',
    entry_points={'console_scripts': [
        'parte1 = nav_autonoma.ros_node:parte1',
        'parte2 = nav_autonoma.ros_node:parte2',
    ]},
)
