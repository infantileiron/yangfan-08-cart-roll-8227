# 蓬庭菜场·搬运手推车滚动工况维修编队

按负载滚测表现把手推车排入不同检修台。

模拟团队为 蓬庭菜场场务组有 18 人与三张专用检修台，每周在开市前检查共用搬运手推车的推行状态。。场务在清场后的直道给手推车装 35 kg 试载，记录启动力、侧偏、振动和滑距。班长以纸条标记上哪张检修台。

- 推起来沉、方向跑偏和地面发颠的车都塞进一个检修队列，来回挪车。
- 多个指标用不同单位，临时按数值大小排序会淹没侧偏和振动。
- 检修员接到只有车号的队列，每组又要多测几台才知道先拆看哪里。

以同一试载、起始速度和直道测量协议汇总的滚测工单。 综合复测、轮架阻力、导向定位和颠簸振动检修岗位消费分组及组代表，检查后单独记录结论。

## 业务模块

| 模块 | 工作内容 | 核心实体 |
|---|---|---|
| 滚动试验单 | CSV 校验、预览实测字段、以完整数据内容的 SHA-256 去重、追溯版本和下载原始数据 | 数据版本 |
| 维修编队 | 按版本与领域参数创建计算单，由独立进程计算；从排队、成功或失败状态追溯 | 计算单 |
| 轮组检修签 | 按业务字段查看度量、比较与排序，下载计算结果 | 计算单及其结果 |
| 检修台交班 | 对结果样本作签发或暂缓，记录理由，导出选中样本并查看审计时间线 | 交接记录 |

## 算法及口径

**Z 标准化诊断特征与 Ward 层次聚类**。输入同工况下的启动力、5 m 横漂、车架振动 RMS 和自由滑行距离。各列减均值并除以总体标准差后，Ward 逐次合并使组内平方和增量最小的两组。用 a 表示样本与本组其他样本的平均距离，b 表示样本到最近其他组的平均距离，轮廓系数等于 (b-a)/max(a,b)。每组代表为与组内所有车标准化欧氏距离之和最小的实车。依据原单位的组中位数对班组关注值排序安排首检台，轮廓系数低于 0.15 或单车组先人工复测。拒绝重复车号、混合工况、非数值、少于 8 辆车、组数超过不同工况向量数量以及输入超过 500 辆。分组与派台用于排队，检修员通过实物检测确认故障。

录入参数 **切分组数**，默认 4，允许范围 2–7。改变同一批滚测车的编队粒度。组较细时，以代表车复测评估能否共用一张检修台。

演示集 `pengting_cart_roll_35kg_20261125.csv` 由 `backend/src/business/demo.py` 用固定数据或固定随机种子生成。工作台保留每次运行使用的输入版本、参数、结果和签审人。业务判断由服务端执行，前端图表直接读取返回的数值。

## 一天的工作剧本

1. 05:30，场务清出 5 m 测线，确认每辆车均使用 35 kg 试载和相同起始速度。
2. 05:40，领班导入 pengting_cart_roll_35kg_20261125.csv 的 64 辆车。
3. 05:45，按综合复测、轮架阻力、导向定位、颠簸振动四种常见工况试分 4 组。
4. 05:50，检查启动力约 130 N 的 PT-C17 是否和 PT-C18 归到同组并派轮架阻力台。
5. 05:55，把横漂约 70 cm 的 PT-C33 按导向定位工况交给另一张检修台。
6. 06:00，导出检修签。每个台先拿组代表车复测，后续按相近现象安排拆检。
7. 06:35，检修员完成代表车手工检查后更新检修计划。

## 快速启动

```sh
test -f .env || cp .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose exec -T backend python -m scripts.seed_demo
```

前端在 `http://127.0.0.1:18327`，API 文档在 `http://127.0.0.1:19327/docs`，数据库绑定 `127.0.0.1:17827`。重复运行种子命令保留已有账号和版本。测试验收后用 `docker compose down` 停机可保留数据卷。重置本地演示数据可用 `docker compose down -v --remove-orphans`。

| 角色 | 登录邮箱 | 权限 |
|---|---|---|
| 分析员 | analyst@demo.local | 导入数据、提交计算、查看及导出 |
| 复核员 | reviewer@demo.local | 查看及导出、选择样本、签发或暂缓 |
| 观察员 | viewer@demo.local | 查看及导出已有内容 |

三个演示角色密码均为 `Yangfan-demo-2026`。Compose 默认绑定回环地址。自备数据可关闭 `SEED_DEMO`，并为需登录的环境另配账号和密钥。

## 技术与配置

| 服务 | 技术与职责 |
|---|---|
| frontend | HTML/CSS/JS ES 模块，Nginx 静态页面与同源 API |
| backend | Python 3.11、FastAPI、SQLAlchemy、JWT |
| worker | Python 后台进程，使用 DB 的原子认领、租约与重试，输出 CSV |
| db | MySQL 8.0，存账号、版本、计算单和审计 |
| redis | Redis 7，通知 worker 尽快拾取，任务状态由数据库持久化 |

`FRONTEND_PORT`、`BACKEND_PORT`、`DB_PORT` 管理回环端口，`JWT_SECRET` 为签名密钥，`DB_PASSWORD` 为应用数据库口令，`DB_ROOT_PASSWORD` 为数据库 root 口令，`COMPOSE_PROJECT_NAME` 控制该栈的命名空间。

本地 Python 开发可用 `docker compose up -d db` 启动关系库，并另起一个仅绑定回环的 Redis。Compose 内的 Redis 通过容器网络连接。用 Python 3.11 安装 `backend/requirements.txt` 后，进入 backend 目录，设置 `DATABASE_URL`、`REDIS_URL`、`JWT_SECRET`、`ARTIFACTS_DIR`、`SEED_DEMO`，分别运行 `uvicorn src.main:app --reload`、`python -m src.worker`。ARTIFACTS_DIR 需已存在且由两进程共享。前端可使用 Compose Nginx 镜像并重建以加载修改，或用已有 Nginx 反向代理本地 Python 端口。

`backend/src/business/` 保存本题字段、生成器和算法，`backend/src/services/` 处理资源生命周期，`backend/migrations/` 是初始关系模式，`frontend/src/` 按页面、API、会话、组件、路由及样式组织。前后端枚举分别在 `backend/src/constants/workflow.py` 和 `frontend/src/constants/enums.js`。角色用于 JWT 路由与表单权限，计算状态用于队列与结果页，签审决定用于交接页、审计和签发导出。

## 许可证

批次交付保留原作者权利。单独使用与再分发条款由项目所有者确定。
