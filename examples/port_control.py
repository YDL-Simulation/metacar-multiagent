"""港口多车循环示例：读取状态和观测、调用学生策略、批量控制。

启动港口场景后执行 python examples/port_control.py，按 Ctrl+C 退出。
默认策略让所有车辆停车，不自动完成运输任务。
"""

import argparse
import time

from metacar_multiagent import (
    GearMode,
    ScenarioAPIError,
    ScenarioTaskAPI,
    VehicleControl,
)


def compute_controls(scene, task, states, observations, task_state):
    """在此编写学生算法，返回 {车辆 ID: VehicleControl}。

    scene.roads 提供道路；task.vehicles 提供车辆角色。
    states 提供各车位置和速度；observations[vehicle_id] 是该车局部观测。
    task_state 提供任务进度与共享信息。路线规划和协同策略由学生实现。
    """
    return {
        state.vehicle_id: VehicleControl(brake=1.0, gear=GearMode.PARKING)
        for state in states
    }


def require_port(task):
    if task.scenario_id != "PORT-FOG-01":
        raise SystemExit(f"请启动港口场景。当前场景：{task.scenario_id}")
    return task


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--listen", action="store_true", help="监听，由新版场景主动连接")
    args = parser.parse_args()
    api = ScenarioTaskAPI()
    if args.listen:
        if not hasattr(api, "start_listening"):
            raise SystemExit("当前 SDK 只支持旧场景；--listen 需要支持主动连接的候选 SDK。")
        api = ScenarioTaskAPI(listen=True, timeout=10)
        api.start_listening()
        print("等待港口场景主动连接。请从客户端启动支持主动连接的场景。", flush=True)
    with api:
        task = require_port(api.announced_task if args.listen else api.get_task())
        vehicle_ids = api.get_vehicle_ids()
        if not vehicle_ids:
            print("场景没有任务车辆，请先启动港口场景。")
            return

        try:
            api.stop_vehicles(vehicle_ids)
            scene = api.get_scene_static_data()
            print(f"场景：{task.scenario_name}，道路：{len(scene.roads)}")
            for vehicle in task.vehicles:
                print(f"车辆：{vehicle.vehicle_id}，角色：{vehicle.role}")

            after_sequence = 0
            next_report = 0.0
            while True:
                started = time.monotonic()
                states = api.get_vehicle_states()
                observations = {
                    vehicle_id: api.get_observation(vehicle_id)
                    for vehicle_id in vehicle_ids
                }
                task_state = api.get_task_state()

                # 未被策略返回的车辆默认停车。
                controls = {
                    vehicle_id: VehicleControl(brake=1.0, gear=GearMode.PARKING)
                    for vehicle_id in vehicle_ids
                }
                controls.update(compute_controls(scene, task, states, observations, task_state))
                api.set_vehicle_controls(controls)

                # 如需任务交互，在这里根据任务条件调用 api.interact(...)，
                # 检查返回的 granted/message，并记录进度，避免每轮重复提交。
                for event in sorted(api.get_events(after_sequence), key=lambda item: item.sequence):
                    if event.sequence > after_sequence:
                        print(f"事件 #{event.sequence} [{event.event_type}] {event.message}")
                        after_sequence = event.sequence

                # 每秒输出一次状态，避免每轮刷屏。
                if started >= next_report:
                    print(f"阶段：{task_state.phase}，"
                          f"信号：{task_state.verified_signal_count}/{task_state.total_signal_count}，"
                          f"路口占用：{task_state.intersection_owner or '无'}")
                    for state in states:
                        observation = observations[state.vehicle_id]
                        print(f"  {state.vehicle_id}: 速度={state.speed_mps:.2f} m/s，"
                              f"位置=({state.pose.pos_x:.1f}, {state.pose.pos_y:.1f})，"
                              f"可见对象={len(observation.visible_objects)}")
                    next_report = started + 1.0

                # 目标 10 Hz；实际频率取决于各次网络请求的耗时。
                time.sleep(max(0.0, 0.1 - (time.monotonic() - started)))
        except KeyboardInterrupt:
            print("退出港口示例。")
        finally:
            try:
                if not args.listen:
                    require_port(api.get_task())
                api.stop_vehicles(vehicle_ids)
            except ScenarioAPIError as error:
                print(f"退出停车失败：{error}，请在客户端确认车辆状态。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("已取消等待港口场景。")
    except ScenarioAPIError as error:
        raise SystemExit(f"港口示例运行失败：{error}") from error
