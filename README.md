# metacar-multiagent

`metacar-multiagent` 是基于 `metacar 0.4.0` 的多车协同场景扩展包。它不修改、
覆盖或替换原 `metacar`；旧场景继续使用 `metacar.SceneAPI`，多车任务场景使用
`metacar_multiagent.ScenarioTaskAPI`。

本项目独立维护、独立测试和独立发布。`metacar` 是基础依赖，不是本项目的源码
组成部分。

## 在线文档

[多车 SDK 中文文档](https://metacar-multiagent.readthedocs.io/zh-cn/latest/)提供安装说明、
快速入门和 API 参考。

## 安装

如已下载下面两个 wheel，在它们所在目录执行：

```bash
python -m pip install ./metacar-0.4.0-py3-none-any.whl ./metacar_multiagent-0.1.4-py3-none-any.whl
```

扩展包固定依赖 `metacar==0.4.0`。基础包还需要 numpy、opencv-python、pydantic 等依赖，
安装时应能访问依赖源或已备齐相应文件；仅这两个 wheel 不代表完整的离线安装环境。

也可通过 PyPI 安装：`python -m pip install metacar-multiagent==0.1.4`。
发行状态和安装文件以本仓库的 Release 页面为准。

## 最小示例

源码仓库和源码发行包提供 `examples/minimal_control.py`；wheel 不会将示例安装到当前目录。
该示例适用于场景端监听、Python 主动连接的模式。先在客户端启动场景，等加载完成后，在下载的源码目录执行 `python examples/minimal_control.py`。
支持主动连接的场景按[场景主动连接算法](#场景主动连接算法)运行带 `--listen` 的对应脚本。
港口开发站试用使用开发版客户端。示例仅检查连接和停车，不完成运输任务。

```python
from metacar_multiagent import GearMode, ScenarioTaskAPI, VehicleControl

with ScenarioTaskAPI() as api:
    scene = api.get_scene_static_data()
    task = api.get_task()
    vehicle_ids = api.get_vehicle_ids()

    try:
        api.set_vehicle_controls({
            vehicle_id: VehicleControl(brake=1.0, gear=GearMode.PARKING)
            for vehicle_id in vehicle_ids
        })
    finally:
        api.stop_vehicles(vehicle_ids)
```

道路、车辆、固定布景和已感知障碍通过接口读取。固定任务规则和评分规则以正式文档
为准。

## 港口多车循环示例

安装上述 wheel 并启动港口场景后，在源码目录执行 `python examples/port_control.py`。
脚本持续读取多车状态与观测、批量发送控制，并打印任务进度和新增事件。
在脚本的 `compute_controls()` 中编写学生算法；默认全部停车，不自动完成运输任务。
按 Ctrl+C 退出并尝试停车。客户端重开场景后需重启脚本。

## 厂仓物流多车示例

安装支持厂仓字段的 SDK 后，按以下顺序运行：

1. 关闭已打开的场景窗口，在源码目录执行 `python examples/factory_warehouse_control.py`。
2. 看到「等待厂仓新局」后，在客户端选择厂仓场景的等级 v1、v2 或 v3，然后启动场景。
   如果脚本提示检测到旧场景，关闭旧窗口，等待脚本提示再启动新局。

厂仓任务的 `scenario_id` 为 `v1`、`v2` 或 `v3`。监听模式读取 `announced_task.scenario_id`，旧模式读取 `get_task().scenario_id`。

示例展示场景声明的动作清单、各车观测到的限速牌、解锁后由任务发布的停车坪 ID、
车位编号和扫码点。厂仓的交通信号灯全图返回。其他感知对象按观测车辆中心的
30 m 平面半径返回，忽略遮挡。停放车辆通过 `get_observation()` 读取，
静态布景清单不包含停放车辆。

默认让车辆停车。可在 `compute_controls()` 中填写驾驶策略，并按场景规则实现任务交互，
以推进任务并解锁后续字段。等待连接期间可按 Ctrl+C 取消，连接后按 Ctrl+C 退出并尝试停车。

## 场景主动连接算法

使用支持主动连接的场景和 SDK 0.1.4 时，先关闭旧场景窗口，再运行带 `--listen` 的
对应示例，然后在客户端启动新场景。Python 监听本机 `127.0.0.1:9100`，场景就绪后主动连接。

- 港口：`python examples/port_control.py --listen`
- 厂仓：`python examples/factory_warehouse_control.py --listen`

自编算法可使用 `ScenarioTaskAPI(listen=True)`，现有任务和车辆控制调用保持一致。
`listen_timeout` 默认等待 600 秒，只影响启动等待时间。监听端在握手后可用 `announced_task` 读取场景自报的任务定义，无需提供场景或运行编号。
需要区分监听就绪和接入完成时，可先调用 `start_listening()`，然后调用 `connect()`。
港口需要隔离驾驶与只读观测时，可通过主连接的 `new_channel()` 共用同一个监听端口。
旧场景包也使用 SDK 0.1.4，按各自原有的启动步骤运行示例，省略 `--listen`。

## 开发

先准备 Python 3.10 或更高版本，再安装本项目及开发依赖：

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
```

运行测试：

```powershell
.venv\Scripts\python -m unittest discover -s tests -p "test_*.py" -v
```

构建文档和发布包：

```powershell
.venv\Scripts\sphinx-build -W --keep-going -b html docs docs/_build/html
.venv\Scripts\python -m build
```

发布新版本前，应同步检查 `pyproject.toml`、`metacar_multiagent/__init__.py`、
`docs/conf.py` 和 `scripts/validate_release.py` 中的版本及构建标识，并在全新环境中
验证 wheel 和 sdist 均可与 `metacar 0.4.0` 共存。完整流程见 [发布手册](RELEASING.md)。
