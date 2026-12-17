#!/bin/bash
# Copyright 2026 LUCI Mobility, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Note it is assumed that this file is at the root dir of the package, that is its next to package.xml file

# The stand-alone packages below need luci_messages to compile, and it is not part of the public ROS
# index. Install it from the LUCI apt repository if it is not already installed. This needs root,
# which the development image and the release workflow both run as.
if ! dpkg -s ros-humble-luci-messages > /dev/null 2>&1; then
    curl -fsSL https://sdk.luci.com/ros2/apt/luci-ros2-archive-keyring.gpg \
        -o /usr/share/keyrings/luci-ros2-archive-keyring.gpg || exit 1
    echo "deb [arch=amd64 signed-by=/usr/share/keyrings/luci-ros2-archive-keyring.gpg] https://sdk.luci.com/ros2/apt jammy main" \
        > /etc/apt/sources.list.d/luci-ros2.list
    apt-get update || exit 1
    apt-get install -y ros-humble-luci-messages || exit 1
fi

# Source ROS env
source /opt/ros/humble/setup.bash

# Build package
colcon build

# Setup .deb file rules
rosdep init

# Tell rosdep which apt package provides luci_messages, so the generated .deb files depend on it
cat > /etc/ros/rosdep/luci.yaml <<'EOF'
luci_messages:
  ubuntu:
    jammy: [ros-humble-luci-messages]
EOF
echo "yaml file:///etc/ros/rosdep/luci.yaml" > /etc/ros/rosdep/sources.list.d/30-luci.list

rosdep update

# Start clean so a .deb is always rebuilt. Leftovers from an earlier run make debhelper think the
# package is already built, and no .deb is written. The build directory is hidden (.obj-*).
rm -rf debian obj-* .obj-*

bloom-generate rosdebian

# Build deb file (written to the parent directory of this repo)
fakeroot debian/rules binary

# The stand-alone packages in subdirectories get their own .deb each, because colcon and bloom
# do not look for packages inside a directory that is already a package.
REPO_ROOT="$(pwd)"
STANDALONE_PACKAGES=(luci_full_camera_pointcloud twist_to_joystick_converter)

for package in "${STANDALONE_PACKAGES[@]}"; do
    cd "${REPO_ROOT}/${package}" || exit 1

    # Start clean so nothing from an earlier run ends up in the package
    rm -rf debian obj-* .obj-*

    bloom-generate rosdebian || exit 1
    fakeroot debian/rules binary || exit 1

    # fakeroot writes the .deb to the parent of this directory, which is the repo root. Move it up
    # next to the root package's .deb, which is where sign-package.sh and the release workflow
    # look for it.
    mv "${REPO_ROOT}"/*.deb "${REPO_ROOT}/.." || exit 1

    rm -rf debian obj-* .obj-*
done

cd "${REPO_ROOT}" || exit 1
