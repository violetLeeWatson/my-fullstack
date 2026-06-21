# FastAPI 项目 - 开发

## Docker Compose

- 启动本地堆栈（开发模式）：

```bash
docker compose watch
```

说明：

- `docker compose watch` 是本项目提供的一个便捷命令（或别名/脚本），用于以开发模式启动整个本地服务栈并监视文件变更，以便在源代码修改时能够快速反映到运行的容器中。首次启动时可能需要较长时间，因为需要构建镜像、拉取依赖并且后端会等待数据库就绪并完成初始化。
- 如果你的环境中没有该命令，可使用下面这个等价的通用命令来启动（明确加载开发覆盖文件并在后台运行）：

```bash
docker compose -f compose.yml -f compose.override.yml up -d --build
```

- 查看运行中的容器：

```bash
docker compose ps
```

- 查看所有服务的日志（在另一个终端运行）：

```bash
docker compose logs
```

- 查看某个具体服务的日志（例如后端）：

```bash
docker compose logs backend
```

这些日志能帮助你确认数据库、后端和其他服务是否已成功启动并就绪。

## 访问地址（本地启动后）

- 前端（基于 Docker，按路径路由）： http://localhost:5173
- 后端（基于 OpenAPI 的 JSON Web API）： http://localhost:8000
- 后端交互式文档（Swagger UI）： http://localhost:8000/docs
- 数据库管理（Adminer）： http://localhost:8080
- Traefik 仪表盘（查看代理路由）： http://localhost:8090

说明：第一次启动服务时，后端可能需要等待数据库初始化完成；请通过日志观察启动进度。

## Mailcatcher

Mailcatcher 是一个简单的本地 SMTP 服务器，用于捕获开发环境中后端发送的邮件。它不会将邮件发送到真实邮箱，而是通过网页界面展示捕获到的邮件内容。

用途：

- 在开发时测试邮件功能（如注册确认、重置密码邮件等）。
- 检查邮件内容与格式是否正确。
- 在不发送真实邮件的情况下调试邮件相关逻辑。

本项目在本地 Docker Compose 模式下已将后端配置为使用 Mailcatcher（SMTP 端口 `1025`），捕获到的邮件可在浏览器中访问：

```text
http://localhost:1080
```

## 本地开发（切换到本地开发服务器）

Docker Compose 的配置让各个服务在 `localhost` 的不同端口上可用，这样你可以选择在容器中运行服务，或者在本地直接运行某个服务的开发服务器以便调试。

优点：使用相同端口号可以方便地在容器与本地开发服务器之间切换，而不需要修改其他服务的配置。

示例：在另一个终端将 `frontend` 服务停止，然后在本地启动前端开发服务器：

```bash
docker compose stop frontend
bun run dev
```

说明：

- 本项目示例使用 `bun run dev` 启动前端本地开发服务器；如果你使用 `pnpm`/`npm`/`yarn`，请使用相应的命令（例如 `pnpm dev`、`npm run dev` 或 `yarn dev`）。
- 停止容器内的 `frontend` 服务后，本地开发服务器可以占用相同的端口（`5173`），与其他容器服务（例如后端、数据库）无缝协作。

同理，你也可以停止容器内的 `backend` 服务并在本地运行后端开发服务器：

```bash
docker compose stop backend
cd backend
fastapi dev app/main.py
```

说明与替代方案：

- 上述 `fastapi dev` 是一种用于在本地以自动重载模式运行后端的便捷命令；如果不可用，可以使用 `uvicorn`：

```bash
uvicorn app.main:app --reload --port 8000
```

## 在 `localhost.tiangolo.com` 下使用 Docker Compose（本地域名模拟子域）

默认情况下，Docker Compose 在 `localhost` 上使用不同端口来暴露各个服务；在生产环境中通常会为不同服务使用不同子域，例如 `api.example.com`（后端）和 `dashboard.example.com`（前端）。

为方便在本地测试子域路由，本项目支持使用 `localhost.tiangolo.com`（及其子域）来把子域名解析到 `127.0.0.1`，从而模拟真实的子域访问行为。

如果你想在本地使用该方法，请修改本地 `.env` 文件：

```dotenv
DOMAIN=localhost.tiangolo.com
```

修改后重新启动开发堆栈：

```bash
docker compose watch
```

说明：

- 修改 `DOMAIN` 会影响 Traefik 的配置，使其把 `api.localhost.tiangolo.com` 转发到后端，把 `dashboard.localhost.tiangolo.com` 转发到前端。`localhost.tiangolo.com` 是一个特殊的域名（以及其所有子域）被配置为解析到 `127.0.0.1`，用于本地测试子域路由。如果在你的环境中该域名无法生效，可以通过修改本机的 `/etc/hosts`（或 Windows 的 `C:\Windows\System32\drivers\etc\hosts`）来添加相应映射，或使用类似 `nip.io` 的服务。

开发时仓库内包含的 `compose.override.yml` 会在本地启用一个用于测试的 Traefik，以便你在本地验证子域路由是否按预期工作。

## Docker Compose 文件与环境变量

项目包含：

- `compose.yml`：主 Compose 配置，包含所有服务的基础配置，通常在所有环境中通用。
- `compose.override.yml`：开发环境的覆盖配置，例如把源代码挂载为卷以实现热重载。这在本地开发时会自动应用。

这些 Compose 文件会读取项目根目录下的 `.env` 文件，用来注入容器内需要的环境变量。

如果你在脚本中或在 shell 中设置了额外的环境变量（例如在启动前导出），Compose 也会使用这些值。修改完变量后请重启堆栈以使其生效：

```bash
docker compose watch
```

## `.env` 文件

`.env` 文件包含你项目的配置项、生成的密钥和密码等敏感信息。

建议：

- 如果你的仓库是公开的，请不要把含有敏感信息的 `.env` 提交到 Git。可以把一个 `.env.example` 或模板文件提交到仓库，实际的 `.env` 由 CI/CD 或部署过程注入。
- 在 CI/CD（如 GitHub Actions）中，通常会把敏感的环境变量配置为 `Secrets`，并在部署或构建时注入到运行环境中。

## 预提交钩子与代码格式化（Pre-commits and linting）

本项目使用 `prek`（现代的 pre-commit 替代工具）来进行代码格式化和静态检查。`prek` 在你执行 `git commit` 之前运行，确保提交的代码符合项目的格式和质量要求。

仓库根目录包含一个 `.pre-commit-config.yaml` 配置文件来定义要运行的检查项。

### 将 `prek` 安装到本仓库以便自动运行

`prek` 已作为项目依赖的一部分。在安装了项目依赖并确保有可用的 `uv` 工具后，你可以在 `backend` 目录下执行：

```bash
uv run prek install -f
# 预期输出示例：
# prek installed at `../.git/hooks/pre-commit`
```

说明：

- `uv run prek install -f` 会把 `prek` 安装为 Git 的 `pre-commit` 钩子，`-f` 表示强制覆盖已有的钩子（如果存在）。这样在每次 `git commit` 时，`prek` 会自动运行并在必要时修复或阻止不符合规则的提交。

示例工作流程：

1. 你修改了一些文件并运行 `git commit`。
2. `prek` 钩子检查并自动格式化/修复代码（如果可以）。
3. `prek` 可能要求你再次 `git add` 修复后的文件，然后重新运行 `git commit`。

### 手动运行 `prek` 钩子

如果你想在提交前手动对所有文件运行 `prek`，可以使用：

```bash
uv run prek run --all-files
```

示例输出（通过检查的钩子会显示 Passed）：

```text
check for added large files..............................................Passed
check toml...............................................................Passed
check yaml...............................................................Passed
fix end of files.........................................................Passed
trim trailing whitespace.................................................Passed
ruff.....................................................................Passed
ruff-format..............................................................Passed
biome check..............................................................Passed
```

## 本地开发常用 URL 汇总

开发环境（默认）:

- 前端： http://localhost:5173
- 后端： http://localhost:8000
- Swagger UI（交互式文档）： http://localhost:8000/docs
- ReDoc（替代文档）： http://localhost:8000/redoc
- Adminer： http://localhost:8080
- Traefik UI： http://localhost:8090
- MailCatcher： http://localhost:1080

使用 `localhost.tiangolo.com` 域名配置时（模拟子域）：

- 前端： http://dashboard.localhost.tiangolo.com
- 后端： http://api.localhost.tiangolo.com
- Swagger UI： http://api.localhost.tiangolo.com/docs
- ReDoc： http://api.localhost.tiangolo.com/redoc
- Adminer： http://localhost.tiangolo.com:8080
- Traefik UI： http://localhost.tiangolo.com:8090
- MailCatcher： http://localhost.tiangolo.com:1080

---

完成说明：我已将 `development.md` 翻译为中文，并在每个关键操作点加入了操作说明、命令示例与注意事项。请查看同级目录下的 [development_CN.md](development_CN.md) 并告知是否需要更精简或更详尽的版本，或是否需要我将改动提交为 Git commit。
