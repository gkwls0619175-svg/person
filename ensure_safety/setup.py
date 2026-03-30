from setuptools import setup

package_name = 'ensure_safety'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='cho-hajin',
    maintainer_email='cho-hajin@todo.todo',
    description='SCAR Robot Safety Control Package',
    license='TODO: License declaration',
    tests_require=['pytest'],
    # [수정된 부분] 
    entry_points={
        'console_scripts': [
            # '호출할이름 = 패키지명.파일명:함수명'
            'ensure_safety = ensure_safety.ensure_safety:main',
        ],
    },
)
