安装与最小示例
==============

在 Python 3.10 或更高版本的虚拟环境中安装。本扩展固定依赖
``metacar==0.4.0``，安装可能需要联网下载其他依赖。使用本地 wheel
时，安装方式见 :doc:`首页 <index>`。

.. code-block:: console

   python -m pip install metacar-multiagent==0.1.4
   python -m pip check

.. _scene-connects-to-algorithm:

场景主动连接算法
----------------

以下步骤适用于支持主动连接的港口和厂仓场景。先关闭已打开的场景窗口，
从源码仓库或源码发行包获取示例，并进入包含 ``examples`` 的目录。通过 wheel
安装 SDK 后，仍需单独获取示例文件。

1. 在已安装 SDK 的环境中执行对应场景的命令。

   港口命令

   .. code-block:: console

      python examples/port_control.py --listen

   厂仓命令

   .. code-block:: console

      python examples/factory_warehouse_control.py --listen

2. 看到「等待港口场景主动连接」或「等待厂仓场景主动连接」后，在客户端启动
   对应场景。Python 会在本机 ``127.0.0.1:9100`` 等待，场景就绪后主动接入。
   测试环境使用开发版客户端。
3. 连接成功后，示例会输出车辆或任务状态。默认策略让车辆停车。按
   :kbd:`Ctrl+C` 可取消等待，或在运行中退出并尝试停车。

厂仓示例使用任务定义中的 ``scenario_id`` 区分 v1、v2、v3。监听模式读取 ``announced_task.scenario_id``，旧模式读取 ``get_task().scenario_id``。旧场景包使用 SDK 0.1.4 时按原有启动顺序操作，运行配套示例时省略 ``--listen``。

最小示例
--------

本示例适用于场景端监听、Python 主动连接的模式。从源码仓库、源码发行包或学生资料包获取 ``examples/minimal_control.py``，在包含 ``examples`` 的目录执行命令。示例不随 wheel 安装。先在客户端启动场景，等场景加载完成后运行：

.. code-block:: console

   python examples/minimal_control.py

支持主动连接的场景按 :ref:`scene-connects-to-algorithm` 启动。港口开发站试用使用开发版客户端。
最小示例读取公开信息并停车，用于检查连接。任务与评分以配套正式文档为准。
连接失败时先核对场景版本、连接模式和启动顺序。反馈时附上 Python、SDK、场景版本及原始报错。
