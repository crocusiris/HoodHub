# 拾光小站 HoodHub · 校园二手交易助手

Vue 3 和 Vite 构建的校园客服前端。在配套 [HoodHub 主仓库](https://github.com/crocusiris/HoodHub) 中可直接运行 `bash scripts/campus_demo.sh`，使用本地模型和示例资料。单独开发前端时请先启动对应后端。

## 功能

- 智能客服提供校园交易常见问题、多轮问答、回复复制和逐条协作详情。
- 知识库支持搜索交易指南、添加文档、上传文件和重新加载客服规则。
- 评测中心展示任务进度、结果、回归项和失败原因。
- 点击侧栏底部的用户栏或顶部连接状态可切换 Python 或 Java、配置服务地址和会话。Python 访问令牌只保存在当前页面内存中。

## 对话与测试

最近对话按用户、后端和服务地址隔离，当前标签页最多保存 15 个会话，每个会话保留最近 40 条消息。移除对话只清除本页记录，不会删除后端记忆。请勿在演示环境输入真实个人资料。

使用 Node.js 22.12 或以上版本。在前端目录运行 `npm ci` 后，执行 `npm test` 进行单元测试，执行 `npm run build` 生成 `dist/`。需要验证整套校园演示时，请参考 Python 项目根目录的 `scripts/verify_campus_ui.py`。

## 默认后端地址

| 后端 | 默认地址 |
|------|----------|
| Python | `http://localhost:8000` |
| Java | `http://localhost:8080` |

开发模式下，Vite 会代理：

| 前端路径 | 代理到 |
|----------|--------|
| `/api/python` | `http://localhost:8000` |
| `/api/java` | `http://localhost:8080` |

Docker 模式下，Nginx 会通过运行时注入的地址访问后端。默认仍指向宿主机上的 Python / Java 服务。

## 本地运行

安装依赖：

```bash
npm ci
```

启动：

```bash
npm run dev
```

访问：

```text
http://localhost:5173
```

如果后端端口不是默认值，可以启动时覆盖：

```bash
VITE_PYTHON_API_URL=http://localhost:8000 \
VITE_JAVA_API_URL=http://localhost:8080 \
npm run dev
```

## Docker 部署

先分别配置 `../EchoMind/.env` 和 `../EchoMindJava/.env`，再启动完整服务：

```bash
docker compose up -d --build
```

独立 Compose 部署沿用原目录结构。HoodHub 后端目录为 `EchoMind`，HoodHubFrontend 前端目录为 `EchoMindFrontend`。以下路径相对于前端目录。

```text
../EchoMind
../EchoMindJava
./
```

访问前端：

```text
http://localhost
```

如果只想暴露前端端口，可改 `FRONTEND_PORT`，默认仍可通过 `80` 统一入口访问。

停止：

```bash
docker compose down
```

## 后端启动参考

Python 版默认：

```text
http://localhost:8000
```

Java 版默认：

```text
http://localhost:8080
```

两个后端不需要同时启动。前端页面里选择当前要调试的后端即可。


后端 Compose 服务通过 `env_file` 自动读取各自项目的 `.env`，普通启动不再需要额外 `--env-file`。
共享 Redis 的密码和前端端口仍由前端目录的 `.env`、shell 或显式 `--env-file` 提供；
Compose 中的 Redis 连接配置会覆盖后端文件内的 Redis 设置，保证两个后端连接同一个服务。
Python 文件中的 `EVAL_JUDGE_MODEL`、`EVAL_JUDGE_MAX_TOKENS` 等配置也会完整传入容器。
手动选择的后端不会因健康检查失败而改变；切换后端后，旧请求不能覆盖新页面的状态或回复。
