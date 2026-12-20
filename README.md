# big-ros2-extensions

[big-ros2](https://github.com/yourbusiness/big-ros2) 框架的扩展工作空间：存放具体机器人的适配包（`RobotAdapter`）。框架本身不含任何
机器人，适配包在这里独立构建，通过 `big_ros2.robot_adapters` entry point 向框架注册 `RobotAdapterSpec`，
资产（launch、config、description）安装到 `<share>/<adapter_pkg>/`。

## 包

### `big_ros2_go2_adapter` — Go2 仿真适配包

- entry point：`go2_sim = big_ros2_go2_adapter.adapter:describe`（`mode=sim`，`supports_world`、`supports_headless`）
- `config/go2_sim.yaml`：Go2 仿真 RobotProfile（providers：`camera_topic` / `synthetic` / `scripted` / `timed`；
  `cmd_vel_type: Twist`；`nav2.distro: jazzy`；12 个生命周期节点）
- `config/runtime.env`：运行环境，由 site 的 `runtime_env: pkg://big_ros2_go2_adapter/config/runtime.env` 引用
- `launch/sim.launch.py`：参数 `world`（由 site 传入）、`headless`、`use_sim_time`、`x_pose`、`y_pose`、
  `z_pose`（默认 0.0，框架不传）、`yaw`
- `description/`：URDF / xacro 与 DAE 网格
- `big_ros2_go2_adapter/`：`adapter`、`gait`、`gait_anim`、`stand_pose`
- `test/`：模型、步态、launch 契约、profile、runtime.env 测试

## 构建与测试

先构建并 source 框架工作空间，再构建本工作空间：

```bash
source /opt/homebrew/opt/ros2-jazzy/setup.zsh

cd ~/Desktop/big-ros2
colcon build --symlink-install && source install/setup.zsh

cd ~/Desktop/big-ros2-extensions
colcon build --symlink-install && source install/setup.zsh
colcon test && colcon test-result --verbose
```

## 运行环境（runtime.env）

site 通过 `runtime_env` 引用它，框架的入口脚本在引导阶段会 source 它。它负责 source ROS、框架工作空间
（`BIG_ROS2_WS_ROOT`，未设时默认 `$PWD`）与扩展工作空间（`BIG_ROS2_EXT_WS`，未设时按自身路径推导：
安装布局向上 5 级、源码树布局向上 3 级）的 install，并设置：

| 变量 | 默认 | 覆盖方式 |
|---|---|---|
| `ROS_DOMAIN_ID` | `75` | `ROS_DOMAIN_ID_OVERRIDE` |
| `RMW_IMPLEMENTATION` | `rmw_cyclonedds_cpp` | 直接设该变量 |
| `GZ_PARTITION` | `big_ros2_go2` | `GZ_PARTITION_OVERRIDE` |
| `GZ_IP` | `127.0.0.1` | 直接设该变量 |

ROS 的 setup 路径可用 `ROS_SETUP_BASH` / `ROS_SETUP_ZSH` 覆盖。

手动终端：`export BIG_ROS2_WS_ROOT=<框架工作空间>` 后 source 安装后的
`<ext_ws>/install/big_ros2_go2_adapter/share/big_ros2_go2_adapter/config/runtime.env`（兼容 bash 与 zsh）。

## 使用

不单独运行，由 `big-ros2` 的 bringup 按 site 配置拉起（site 数据在
[big-ros2-sites](https://github.com/yourbusiness/big-ros2-sites) 仓库的 `go2_factory_20x15`）：

```bash
bash ~/Desktop/big-ros2/install/big_ros2_bringup/share/big_ros2_bringup/scripts/mapping/01_start.sh \
  --site=go2_factory_20x15 --headless --no-rviz
```

## 注意

- Gazebo 资源路径：`GZ_SIM_RESOURCE_PATH` 追加的是本包 share 目录的上一级（不是 share 本身）。
- 在源码树里直接跑 pytest 会在 `launch/` 下生成 `__pycache__`；`setup.py` 用 `rglob('*')` 收集
  launch / config / description，可能让之后一次 `colcon build --symlink-install` 报 `File exists`
  （`colcon test` 不写字节码，不受影响）。
