# my_driver：Jetson 传感器启动配置

适用于 Jetson Orin NX、ROS 2 Humble，以及 `nagisa1201/commonly:ros2-humble-arm-driver-v1.0`。本包保存启动文件和设备配置；Livox、RealSense 和 RoboSense 驱动由镜像提供。无需重新构建镜像即可更新本包。

## 首次准备：Jetson 宿主机

MID360S 接达妙 V2 的“核心板引出”网口并单独供电；D435i 接 USB 3.x 接口。雷达地址采用本次实际检测到的 `192.168.1.148`，Jetson 的有线地址为 `192.168.1.5/24`。Wi-Fi 的 `192.168.31.50` 用于 SSH 和上网，不能填进雷达的 `host_ip`。

在宿主机确认链路和地址：

```bash
ip -br link show enP8p1s0
ip -br addr show enP8p1s0
```

应有 `LOWER_UP` 和 `192.168.1.5/24`。此前使用 `ip addr` 设置的是临时地址。需要重启后保留时，在宿主机创建一次 NetworkManager 连接（先用 `nmcli connection show` 确认没有同名连接）：

```bash
sudo nmcli connection add type ethernet ifname enP8p1s0 con-name mid360s \
  ipv4.method manual ipv4.addresses 192.168.1.5/24 \
  ipv4.never-default yes ipv6.method disabled connection.autoconnect yes
sudo nmcli connection up mid360s
```

仅配置雷达网口，不设置网关或 DNS，保留 Wi-Fi 上网。已有 `mid360s` 配置时不要重复创建。配置文件不会自动修改宿主机网络。

## 拉取代码并进入容器

在 Jetson 的仓库根目录运行：

```bash
git pull
docker compose -f .devcontainer/docker-compose.yml up -d
docker exec -it driver_arm_container_dev fish
```

Compose 将当前仓库挂载到 `/home/nagisa/ros2_ws`，使用 host 网络并映射 USB 设备。现有同名容器若由别处的 Compose 创建，应先核对来源，不要同时运行两套。Compose 修改后重建该容器会中断其中的进程。

也可通过 VS Code 的 Dev Containers 打开仓库；`.devcontainer/devcontainer.json` 已匹配 `driver-arm-service` 和用户 `nagisa`，首次创建会自动编译 `my_driver`。

## 编译：在容器内

以下使用 Bash，fish 用户先输入 `bash`。第一次使用或每次 `git pull` 后执行：

```bash
cd /home/nagisa/ros2_ws
source /opt/ros/humble/setup.bash
source /home/nagisa/packages/ws_livox/install/setup.bash
source /home/nagisa/packages/ros_ws/install/setup.bash
colcon build --symlink-install --packages-select my_driver --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
```

后续新终端中仍需加载工作空间环境；镜像的 fish 配置会在该文件存在时加载它。不要把 x86 主机的 `build/`、`install/`、`log/` 复制到 Jetson，应在各自容器中编译。

## MID360S

```bash
ros2 launch my_driver mid360_bringup.launch.py
```

默认不启动 RViz，直接由官方驱动发布 `/livox/lidar`（`sensor_msgs/msg/PointCloud2`）和 `/livox/imu`。不再依赖外部 `perception/Mid360Bridge`，也不会生成以前转换后的 `/livox/lidar/pc`。下游算法必须匹配官方点云字段和消息类型。

需要 Livox 自定义点云消息的算法使用：

```bash
ros2 launch my_driver mid360_bringup.launch.py xfer_format:=1
```

有桌面显示且需要查看 PointCloud2 时使用 `use_rviz:=true`；配套 RViz 文件不显示 CustomMsg。不要同时运行本 launch 与官方 `msg_MID360s_launch.py`，否则 UDP 端口会冲突。

保留原文件名 `config/MID360_config_148.json`，内容已经改成 MID360S 格式：

- `Mid360s.host_net_info[0].host_ip`：`192.168.1.5`，Jetson 有线地址。
- `lidar_configs[0].ip`：`192.168.1.148`，本台雷达地址。

换设备时修改该 JSON，或通过 `config_file:=/绝对路径/配置.json` 指定其他文件；不需要修改镜像内官方驱动的配置。

在另一个已加载工作空间环境的容器终端验证，分别运行并以 Ctrl+C 结束：

```bash
ros2 topic hz /livox/lidar
ros2 topic hz /livox/imu
```

## D435i

保留原有彩色流模式（848×480，60 FPS；深度和 IMU 关闭）：

```bash
ros2 launch my_driver realsense_bringup.launch.py
```

需要同时验证彩色、深度和相机 IMU 时使用新增配置：

```bash
ros2 launch my_driver realsense_bringup.launch.py config_file:=/home/nagisa/ros2_ws/src/my_driver/config/realsense_full.yaml
```

完整配置使用彩色/深度 640×480、30 FPS，开启陀螺仪、加速度计和线性插值合并 IMU。默认日志级别为 `info`，可通过 `log_level:=debug` 调试。配置由镜像中官方 `rs_launch.py` 读取，使用平铺 YAML 参数，无需 `ros__parameters` 包装。

先在容器检查 `rs-enumerate-devices`，再启动驱动。USB 权限、USB 3.x 链路及固件兼容性仍需在真机验证；不要同时启动两份相机驱动。默认命名空间 `/`、相机名 `camera`，可检查：

```bash
ros2 topic list
ros2 topic hz /camera/color/image_raw
ros2 topic hz /camera/depth/image_rect_raw
ros2 topic hz /camera/imu
```

后两项只在完整配置中启用。当前不启动额外的 `python_pkg/image_bridge`。

## RoboSense Airy（可选）

保留 `rs_airy.launch.py` 和原有配置，默认关闭 RViz，仅启动镜像内官方 `rslidar_sdk`。不再启动仓库中不存在的 `perception/official_to_lidar.py`，IMU 保持驱动原始坐标系，不进行自定义坐标变换。

该配置也发布 `/livox/lidar`；不要与 MID360S 同时启动，除非先修改话题名并配置各自网络。使用 MID360S+D435i 时无需运行 Airy launch。

## 提交与验证

本包依赖镜像中已有的驱动，不包含驱动源码或 ARM64 二进制。启动文件和配置可在不同架构上使用，但各平台的驱动必须分别编译。

本地编译/参数检查不代替 Jetson 的点云、图像、IMU 和长期运行验证。`package.xml` 的许可证仍需由仓库作者确定后填写。
