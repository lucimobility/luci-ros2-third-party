# Third Party Node

## Summary

This repo is for open source packages provided by researchers and the community using the LUCI ROS2 SDK

## Packages in this repo

- [luci_third_party](docs/third_party_package.md) - the root package: launch files for the chair interface and transforms, and the robot description (URDF).
- [luci_full_camera_pointcloud](luci_full_camera_pointcloud/) - combines the left, right and rear depth images into one point cloud.
- [twist_to_joystick_converter](twist_to_joystick_converter/) - converts `cmd_vel` (`Twist`) into LUCI joystick commands. Read its README before driving a chair.

## How to contribute

This project welcomes third-party code via pull requests.

You are welcome to propose and discuss enhancements using project issues.

Branching Policy: The latest tag on the main branch is considered stable. The main branch is the one where all contributions must be merged before being promoted to a tagged release. If you plan to propose a patch, please commit into its own feature branch.

All contributions must comply with the project's standards:

Every example / source file must refer to LICENSE
Every example / source file must include correct copyright notice

Depending on your language used it is expected you follow one of two styling guides

- Python use [PEP8](https://peps.python.org/pep-0008/) Standard
- C++ use [clang](https://clang.llvm.org/docs/ClangFormat.html) formatting

Please familiarize yourself with the Apache License 2.0 before contributing.

### Adding a new package

See [luci_full_camera_pointcloud](luci_full_camera_pointcloud/)
for an example of a third-party-contributed package that follows the conventions above (license
header, copyright notice, `NOTICE.md` for third-party dependencies, README).
[twist_to_joystick_converter](twist_to_joystick_converter/) is the equivalent example for a
Python (`ament_python`) package.

## Contributing to existing LUCI Packages

If there are bugs or feature you would like to see addressed / added to existing LUCI ROS2 packages, please open an issue in the [luci-ros2-sdk repo](https://github.com/lucimobility/luci-ros2-sdk).

## Example and general use based changes

For changes that are in reference to examples or general information about how to use the SDK the [luci-ros2-sdk repo](https://github.com/lucimobility/luci-ros2-sdk) is where PRs should be made

## Added functionality or new package changes

For changes that are an additional feature / package or is a fix to an existing third-party package please open a PR and issue in the this repo [third-party repo](https://github.com/lucimobility/luci-ros2-third-party). This repo was setup to allow a single point of collaboration for all users of the SDK if they desire to push the project forward with their contributions.

We see this SDK as a method to get researchers and hobbyists alike all working towards the goal of a better world for those who use powered mobility.

It should also be noted that based on the usefulness of a contributed package or its direct reliance on LUCI we may decide to pull individual packages or code out of the third party repo and into its own separate repo / LUCI package binary.

An example of this would be if a LUCI specific URDF were developed we would pull this into a specific URDF package separate from third party.

## How to make a new feature PR

In order to get a new feature or change into the next official LUCI ROS2 SDK release please follow the steps listed below

- Fork the Project
- Create your Feature Branch (git checkout -b feature/AmazingFeature)
- Commit your Changes (git commit -m 'Add some AmazingFeature')
- Push to the Branch (git push origin feature/AmazingFeature)
- Open a Pull Request

## Guidelines for Pull Requests

How to get your contributions merged smoothly and quickly.

- Create small PRs that are narrowly focused on addressing a single concern. Create multiple PRs to address different concerns.

- For speculative changes, consider opening an issue and discussing it first.

- Provide a good PR description as a record of what change is being made and why it was made. Link to a GitHub issue if it exists.

- If you are adding a new file, make sure it has the copyright message template at the top as a comment. You can copy over the message from an existing file and update the year.

- Unless your PR is trivial, you should expect there will be reviewer comments that you'll need to address before merging. We expect you to be reasonably responsive to those comments, otherwise the PR will be closed after 2-3 weeks of inactivity.

- Maintain clean commit history and use meaningful commit messages. PRs with messy commit history are difficult to review and won't be merged. Use rebase -i to curate your commit history.

- Keep your PR up to date with upstream/main (if there are merge conflicts, we can't really merge your change).

- Depending on the aggressiveness of a change reviewers may ask that you include unit tests to make sure there is a proper level of code coverage.

- Exceptions to the rules can be made if there's a compelling reason for doing so.

## Building

In order to build and develop this package users can use the LUCI provided development docker image that comes pre installed with ROS2 and all supporting dev tools. To get this image run `docker run -d -it -p 8765:8765 ghcr.io/lucimobility/luci-sdk-development-image:latest`. This will get the latest development image provided from the GitHub Container Registry. This image is updated at minimum every major release of the SDK.

Once running the development image run the following steps inside of the container to build the third_party package.

1. `git clone git@github.com:lucimobility/luci-ros2-third-party.git`
2. `cd luci-ros2-third-party`
3. `colcon build`
4. `source install/setup.bash`

At this point any node should be available to your system through a `ros2 run` command.

The repo also contains stand-alone packages in subdirectories: `luci_full_camera_pointcloud` and `twist_to_joystick_converter`. The `colcon build` above only builds the root `luci_third_party` package, because colcon does not look for packages inside a directory that is already a package. To build one of the stand-alone packages, point colcon at it, for example `colcon build --paths twist_to_joystick_converter`. Each has its own README.

### Installing from apt

You do not need to build from source to use the stand-alone packages. They are published to the LUCI apt repository and are already installed in the LUCI SDK Docker image:

```bash
sudo apt install ros-humble-luci-full-camera-pointcloud ros-humble-twist-to-joystick-converter
```

### Customizing a package

To change one of the stand-alone packages for your own use, you do not need to uninstall the apt package or rename yours. Copy or fork the package into your own workspace and build it there:

```bash
colcon build --symlink-install --paths <path to your copy of the package>
source install/setup.bash
```

Source your workspace after the ROS installation. ROS 2 uses the copy from your workspace ahead of the installed one with the same name, so `ros2 run` and `ros2 launch` pick up your changes. A few things to know:

- Source `install/setup.bash` in every new terminal, or the installed version runs instead.
- In Docker, keep your workspace on a mounted volume (for example `-v ~/ros2_ws:/root/ros2_ws`). Edits made inside a container are lost when it is removed.
- The image pins `luci_messages` and the other LUCI packages to the SDK release's versions, so your copy builds against those.

**NOTE: There is also a provided `build-package.sh` script that can be used to build the ROS packages and installable `.deb` files. This is what the LUCI team uses for its automatic deployments. It generates one `.deb` for the root `luci_third_party` package and one for each stand-alone package.**

**Please be aware that the `sign-package.sh` script is NOT to be run by anyone outside of the LUCI company. It will fail if run by anyone without proper credentials and is only for the automated release process used by LUCI.**

## Releasing new version (FOR LUCI EMPLOYEES ONLY)

This release process versions the root `luci_third_party` package. The stand-alone packages
(`luci_full_camera_pointcloud`, `twist_to_joystick_converter`) have their own `package.xml`
versions, which are not changed by it. A release builds and publishes a `.deb` for each of the
three packages, so a stand-alone package's changes reach apt only when this package is released.
Bump a stand-alone package's own `<version>` (and its `setup.py` version, for
`twist_to_joystick_converter`) in the same PR as its changes.

When a new version of this package is ready to be released there are a couple steps to follow. It is important to note that most of the process is automated for convenience and the process should be just a couple of button clicks.

### Steps

1. Update release version

    - This should be its own separate PR and should only update the package.xml `<version> </version>` tag.
    - LUCI follows [semver](https://semver.org/) style versioning so MAJOR.MINOR.PATCH versions are expected.
    - It is okay to not put out versions until multiple changes have happened to the code.
2. Once the version increment is merged you simply need to create an official release in github. Make sure you make the release version the same as what is now in `package.xml`. We have chosen to keep github release and package version in sync.
    - This should trigger an action to auto run called `Create and Sign Package` which you can monitor in the github actions panel. This should grab the released code, build it, make an installable .deb file for each package (`luci_third_party`, `luci_full_camera_pointcloud` and `twist_to_joystick_converter`), GPG sign them and publish them to the LUCI apt repository.

If everything went smoothly congratulations the new package will be released and publicly distributable.

**NOTE: Once a PR is merged into the `main` branch the docs site in the `next` version will update with it that evening.**
