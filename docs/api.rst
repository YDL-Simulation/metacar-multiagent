接口参考
========

多车任务接口
------------

.. autoclass:: metacar_multiagent.ScenarioTaskAPI
   :members:
   :undoc-members:

厂仓观测范围
^^^^^^^^^^^^

厂仓 ``get_observation(vehicle_id)`` 的 ``traffic_signals`` 返回全图交通灯状态，
无距离、方向或遮挡限制。其他感知对象（车辆、障碍物和限速牌）按观测车辆中心
的 30 m 平面半径返回，包含 30 m 边界，忽略车头方向和遮挡。共享任务对象
``shared_task_objects`` 仍按场景的任务进度公开。

任务信号 A、B、C 的铭牌 Key 按顺序开放。任一任务车的中心到当前待确认信号点的
平面距离不超过 3 m（含边界）时，该车的 ``get_observation(vehicle_id).visible_objects``
中对应信号的 ``state`` 为 ``key_visible``，``hint`` 给出现场铭牌 Key。
在此范围内用该信号的 ``object_id`` 和正确 Key 提交 ``submit_key`` 才能完成首次确认。

停放车辆是静态布景清单的例外。厂仓 ``get_scene_static_data().static_objects``
不包含停放车辆。停放车辆位于观测半径内时，从 ``get_observation(vehicle_id).visible_objects``
读取停放车辆。

关联灯态与地图道路
^^^^^^^^^^^^^^^^^^

``get_scene_static_data().traffic_signal_approaches`` 返回静态灯控进口。
其中的 ``road_id`` 与 ``roads`` 中的 ``RoadInfo.id`` 一致，也对应实时灯态的
``road_id``。场景内的进口标识为 ``approach_id`` 。南北灯组的 ``signal_group`` 为
``NS`` ，东西灯组为 ``EW`` 。

``get_observation(vehicle_id).traffic_signals`` 的每条记录包含道路和灯组标识、
当前灯色 ``color`` （取 ``red`` 、 ``yellow`` 或 ``green`` ）、当前周期已过去的
``cycle_elapsed_seconds``，以及距下次变色的 ``seconds_until_change``。
两个时间字段均为仿真秒。旧场景省略这两个列表字段时，SDK 分别返回空列表。

路口交互说明
^^^^^^^^^^^^

封闭道路扫描完成后，运输车可在四个入向口之一在线前停稳，再通过 ``request_entry`` 申请通行。信号车可确认信号和扫描路障，路口通行申请限运输车。从 ``get_scene_static_data().junction_arms`` 读取各入口车道、停止线两端点和对应的对侧出口车道。车辆经对应入口驶入，从对侧出口驶出。

任务进行中，同一车辆重复申请或释放不会重复完成通行。重复释放仅确认本车已有结果。路口是否空闲以最新 ``get_task_state().intersection_owner`` 为准。

泊位交付说明
^^^^^^^^^^^^

同一车辆重复提交已完成的泊位（包括任务结束后），仅确认已有交付结果；其他车辆不能再次交付该泊位。

数据模型
--------

.. autopydantic_model:: metacar_multiagent.MultiVehicleSceneStaticData

旧场景省略 ``junction_arms`` 时，默认返回空列表 ``[]``。

.. autopydantic_model:: metacar_multiagent.ScenarioJunctionArm

.. autopydantic_model:: metacar_multiagent.ScenarioTrafficSignalApproach

.. autopydantic_model:: metacar_multiagent.ScenarioTrafficSignalState

.. autopydantic_model:: metacar_multiagent.ScenarioVehicleInfo

.. autopydantic_model:: metacar_multiagent.StaticObjectInfo

.. autopydantic_model:: metacar_multiagent.ScenarioVehicleState

车辆状态说明
^^^^^^^^^^^^

``get_vehicle_states()`` 一次读取全部任务车辆状态，可作为一轮多车决策输入；需要新状态时再次调用。

``ScenarioVehicleState.state`` 常见值包括：``Assigned`` 已分配、``Moving`` 移动中、``Waiting`` 等待中、``Parked`` 已驻车、``SafetyStopped`` 超时安全停车、``Completed`` 已完成、``Failed`` 已失败。

``ScenarioVehicleState.speed_mps`` 是车辆当前纵向速度，前进为正、倒车为负，单位为米每秒。``ScenarioVehicleState.control`` 是车辆当前实际生效的控制值。

.. autopydantic_model:: metacar_multiagent.ScenarioTaskDefinition

任务目标

.. autopydantic_model:: metacar_multiagent.ScenarioTaskObjective

共享任务对象

.. autopydantic_model:: metacar_multiagent.ScenarioSharedTaskObject

位置不确定区域

.. autopydantic_model:: metacar_multiagent.ScenarioUncertaintyRegion

.. autopydantic_model:: metacar_multiagent.ScenarioTaskState

.. autopydantic_model:: metacar_multiagent.ScenarioObservation

当前车辆观测对象

.. autopydantic_model:: metacar_multiagent.ScenarioObservedTaskObject

.. autopydantic_model:: metacar_multiagent.ScenarioInteractionResult

.. autopydantic_model:: metacar_multiagent.ScenarioEvent

异常
----

.. autoclass:: metacar_multiagent.ScenarioAPIError

.. autoclass:: metacar_multiagent.ScenarioConnectionError

.. autoclass:: metacar_multiagent.ScenarioProtocolError

.. autoclass:: metacar_multiagent.ScenarioCommandError
