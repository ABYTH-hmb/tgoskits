# ROCK 4D ROS 2 跨机服务发现

此前 RK3588 测试中，IP 可达时仍曾发生 ROS 2 服务发现超时。容器网络、DDS 网卡和初始对端同时变化，难以判断影响因素。需要在同一台主机与 ROCK 4D 上分别对照。前置为任务 10。

## 1. 验证结果

实测使用 RK3576 上的 ChenlongOS。以下记录采自当时的板端环境，离线程序只读取归档文件。

### 1.1 实测记录

八组调用共 24/24 匹配，两次冷启动分别通过 3/3 和 158/158。停用 Linux 专用接口 11.006 秒后恢复，0.843 秒后收到首个响应，恢复后共 28/28。该组采用软件断网，RK3576 上未复现原超时。

### 1.2 离线复核

进入本目录执行 `python3 -B verify.py`，可核对[实测数据](calls.csv)。[汇总](verify.txt)保留不同网卡配置、冷启动和恢复的结果。每组检查三个唯一请求编号。未能在本板复现早前其他平台的超时，无法据此认定唯一原因。

## 2. 实板复现

固定域编号、服务名、设备和启动顺序，只在相邻对照中改变一个条件。组合 host 与 macvlan、自动与指定网卡、是否配置初始对端，记录发现时间和请求编号。

### 2.1 环境准备

实验网段使用专用以太网接口。PC 为 `169.254.63.129/16`，板端为 `169.254.63.130/16`。两端装有 ROS 2 Humble 和 Fast DDS。将 [环境文件](../humble/ros-env.sh) 放入板端 `/root/r4check/humble`，核对其库路径。先确保 IP 双向可达。

### 2.2 操作步骤

运行 `python3 make-profiles.py` 生成两端共 8 个 XML。板端把服务端程序、脚本和 XML 放在 `/root/r4check/t3`。分别把下列示例中的 peers 改为 auto、bound、peers、autopeer，Linux 客户端分 host 和 macvlan 两组。auto 使用默认发现，bound 限定网卡，autopeer 指定初始对端，peers 同时限定网卡与初始对端。

```sh
# Board
sh /root/r4check/t3/serve.sh peers

# Linux client with the corresponding DDS interface, after SERVER_READY
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp ROS_DOMAIN_ID=49 ROS_LOCALHOST_ONLY=0
export FASTRTPS_DEFAULT_PROFILES_FILE="$PWD/pc-peers.xml"
export FASTDDS_DEFAULT_PROFILES_FILE="$PWD/pc-peers.xml"
python3 -u probe.py client 0
```

当时使用 WSL2 Linux OCI 容器，经独立虚拟网卡和 UDP 转发连接物理网段。复跑应先确认 Linux 能通过 XML 里的地址双向收包。冷启动分别记录 3/3、158/158。中断实验将 Linux 专用接口 r4dds 停用后恢复，原进程保持运行，恢复后 0.843 秒收到首个响应，后续 28/28 成功。另有 3 次超时发生在中断期间。这组实验覆盖逻辑断网。
