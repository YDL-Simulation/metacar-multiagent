"""厂仓多车示例。先运行本文件，等待提示后启动厂仓场景。"""

import argparse
from contextlib import ExitStack, contextmanager
import time

from metacar_multiagent import (
    GearMode,
    ObstacleType,
    ScenarioAPIError,
    ScenarioConnectionError,
    ScenarioTaskAPI,
    VehicleControl,
)


def compute_controls(scene, task, states, observations, task_state):
    """在这里编写学生策略，返回 {车辆 ID: VehicleControl}。默认停车。"""
    return {
        state.vehicle_id: VehicleControl(brake=1.0, gear=GearMode.PARKING)
        for state in states
    }


def report_observations(observations, task_state):
    print(f"阶段：{task_state.phase}，"
          f"信号：{task_state.verified_signal_count}/{task_state.total_signal_count}")
    for vehicle_id, observation in observations.items():
        for obstacle in observation.obstacles:
            if obstacle.type == ObstacleType.SPEED_LIMIT_SIGN:
                print(f"  {vehicle_id} 观测到限速牌 #{obstacle.id}：{obstacle.extra_info}")

    for obj in task_state.shared_task_objects:
        if obj.object_type == "berth" and obj.parking_area_id and obj.slot_number > 0:
            print(f"  {obj.display_name or obj.object_id}："
                  f"停车坪 ID={obj.parking_area_id}，车位编号={obj.slot_number}")
        if (obj.object_type == "roadblock" and obj.state in {"ready", "resolved"}
                and obj.position is not None):
            p = obj.position
            print(f"  扫码点 {obj.object_id}：({p.x:.1f}, {p.y:.1f}, {p.z:.1f})，状态={obj.state}")


def scene_is_listening():
    try:
        with ScenarioTaskAPI(timeout=1):
            return True
    except ScenarioConnectionError:
        return False


@contextmanager
def wait_for_warehouse(listen):
    if listen:
        if not hasattr(ScenarioTaskAPI, "start_listening"):
            raise SystemExit("当前 SDK 只支持旧场景；--listen 需要支持主动连接的候选 SDK。")
        api = ScenarioTaskAPI(listen=True, timeout=10)
        api.start_listening()
        print("等待厂仓场景主动连接。请从客户端启动支持主动连接的场景。", flush=True)
        with api:
            task = api.announced_task
            if task.scenario_id not in {"undergraduate-basic", "undergraduate-advanced", "vocational"}:
                raise SystemExit(f"请启动厂仓场景。当前场景：{task.scenario_id}")
            yield api, task
        return

    if scene_is_listening():
        print("检测到已打开的场景。请关闭旧场景窗口，继续等待新局。", flush=True)
        while scene_is_listening():
            time.sleep(0.5)

    print("等待厂仓新局。请从客户端启动厂仓场景，按 Ctrl+C 取消。", flush=True)
    previous = None
    while True:
        with ExitStack() as stack:
            try:
                api = stack.enter_context(ScenarioTaskAPI())
                task = api.get_task()
            except ScenarioConnectionError:
                previous = None
            else:
                if task.scenario_id in {"undergraduate-basic", "undergraduate-advanced", "vocational"}:
                    yield api, task
                    return
                if task.scenario_id != previous:
                    print(f"当前场景是 {task.scenario_id}，继续等待厂仓场景。", flush=True)
                    previous = task.scenario_id
        time.sleep(0.5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--listen", action="store_true", help="监听，由新版场景主动连接")
    args = parser.parse_args()
    with wait_for_warehouse(args.listen) as (api, task):
        vehicle_ids = api.get_vehicle_ids()
        if not vehicle_ids:
            raise SystemExit("厂仓场景没有返回任务车辆。")

        try:
            api.stop_vehicles(vehicle_ids)
            scene = api.get_scene_static_data()
            print(f"场景：{task.scenario_name}，道路：{len(scene.roads)}")
            print("场景声明的动作：" + ("、".join(task.allowed_actions) or "无"))
            next_report = 0.0
            while True:
                started = time.monotonic()
                states = api.get_vehicle_states()
                observations = {
                    vehicle_id: api.get_observation(vehicle_id) for vehicle_id in vehicle_ids
                }
                task_state = api.get_task_state()
                terminal = task_state.phase in {"Complete", "Failed", "TimedOut"}
                if started >= next_report or terminal:
                    report_observations(observations, task_state)
                    next_report = started + 1.0
                if terminal:
                    break

                controls = {
                    vehicle_id: VehicleControl(brake=1.0, gear=GearMode.PARKING)
                    for vehicle_id in vehicle_ids
                }
                controls.update(compute_controls(scene, task, states, observations, task_state))
                api.set_vehicle_controls(controls)
                time.sleep(max(0.0, 0.1 - (time.monotonic() - started)))
        except KeyboardInterrupt:
            print("退出厂仓示例。")
        finally:
            try:
                api.stop_vehicles(vehicle_ids)
            except ScenarioAPIError as error:
                print(f"退出停车失败：{error}，请在客户端确认车辆状态。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("已取消等待厂仓场景。")
    except ScenarioAPIError as error:
        raise SystemExit(f"厂仓示例运行失败：{error}") from error
