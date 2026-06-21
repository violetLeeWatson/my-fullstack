# FastAPI 项目 - 部署

你可以使用 Docker Compose 将项目部署到远程服务器。

该项目期望你使用一个 Traefik 代理来处理对外通信并管理 HTTPS 证书。

你也可以使用 CI/CD（持续集成与持续部署）系统来自动化部署，本项目已有使用 GitHub Actions 的配置。

在此之前你需要先完成若干配置。🤓

## 准备工作

- 准备一台可用的远程服务器。
- 将你的域名的 DNS 记录指向这台服务器的 IP 地址。
- 为域名配置通配符子域（wildcard subdomain），例如 `*.fastapi-project.example.com`，这样可以为不同组件使用不同子域（如 `dashboard.fastapi-project.example.com`、`api.fastapi-project.example.com`、`traefik.fastapi-project.example.com`、`adminer.fastapi-project.example.com`），也可以用于 `staging` 环境（例如 `dashboard.staging.fastapi-project.example.com`）。
- 在远程服务器上安装并配置 Docker（Docker Engine，而非 Docker Desktop）。

操作说明（准备工作）:

- 远程服务器：推荐使用常见的 Linux 发行版（如 Ubuntu 20.04/22.04）。确保可以通过 SSH 登录（例如 `ssh root@SERVER_IP`），并且在云服务商控制面板或服务器防火墙放行端口 `22`（SSH）、`80`（HTTP）和 `443`（HTTPS）。

  示例：

```bash
ssh root@your-server-ip
# 更新并升级包
sudo apt update && sudo apt upgrade -y
```

- DNS：在你的域名注册商或 DNS 服务中，添加 A 记录并指向你的服务器 IP；若使用通配符子域，则添加 `*.your-domain` 的 A 记录（有些 DNS 提供商要求同时添加顶级域名记录）。DNS 生效可能需要几分钟到数小时不等。

- 安装 Docker（示意）：请优先参考官方文档。下面是 Ubuntu 系统的常见安装步骤：

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg lsb-release
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
```

  说明：以上命令从 Docker 官方仓库安装 Docker Engine，并包含 `docker compose` 插件。根据你的发行版和安全策略，可能需要采用不同步骤。

## 公共 Traefik（Public Traefik）

我们需要一个 Traefik 代理来处理进入的连接并自动申请/管理 HTTPS 证书。

这部分配置通常只需做一次。

### Traefik Docker Compose

- 在远程服务器上创建用于放置 Traefik Compose 文件的目录：

```bash
mkdir -p /root/code/traefik-public/
```

- 将本地的 Traefik Compose 文件传到服务器（示例使用 `rsync`）：

```bash
rsync -a compose.traefik.yml root@your-server.example.com:/root/code/traefik-public/
```

操作说明：

- `mkdir -p`：在远程服务器上创建目录（含父目录）。
- `rsync -a`：以“归档”模式传输文件，保留权限、时间戳等；比 `scp` 更灵活，可增量传输。若你不熟悉 `rsync`，也可以使用 `scp compose.traefik.yml root@server:/root/code/traefik-public/`。

### Traefik 公共网络（Traefik Public Network）

这个 Traefik 实例期望有一个名为 `traefik-public` 的 Docker “公共网络”，用于与你的其他 stack（Docker Compose 项目）进行通信。

在远程服务器上运行：

```bash
docker network create traefik-public
```

操作说明：

- Docker 网络 `traefik-public` 允许不同的 Compose 项目在同一宿主机上将容器连入同一网络，从而让 Traefik（作为入口代理）能够识别并代理这些服务。通常在 Compose 文件中需要将服务的网络声明为 `external: true` 并使用 `traefik-public`。

### Traefik 环境变量

Traefik 的 Compose 文件在启动前会期望你在终端中设置一些环境变量，下面是在远程服务器中把这些变量导出为 Shell 环境变量的示例：

- 创建用于 HTTP Basic Auth 的用户名，例如：

```bash
export USERNAME=admin
```

- 创建用于 HTTP Basic Auth 的密码，例如：

```bash
export PASSWORD=changethis
```

- 使用 `openssl` 生成 HTTP Basic Auth 所需的“哈希”版本并保存到环境变量：

```bash
export HASHED_PASSWORD=$(openssl passwd -apr1 $PASSWORD)
```

可以检查哈希：

```bash
echo $HASHED_PASSWORD
```

- 设置服务器域名：

```bash
export DOMAIN=fastapi-project.example.com
```

- 设置用于 Let's Encrypt 的邮箱：

```bash
export EMAIL=admin@example.com
```

说明与注意事项：

- `USERNAME`/`PASSWORD`：用于保护 Traefik 仪表盘或管理页面的 HTTP Basic Auth，务必使用强密码。`HASHED_PASSWORD` 是把明文密码用 `openssl passwd -apr1` 转为 Apache-compatible 的加密字符串，直接在 Traefik 的中间件配置中使用更安全。
- 环境变量在当前 shell 会话中是临时的。要持久化这些变量，建议写入服务器上的 `.env` 文件，或者在 systemd 服务 / shell 配置中设置。
- `EMAIL` 不应使用 `@example.com` 之类占位符，需要用真实的邮箱用于 Let's Encrypt 注册与证书续期通知。

### 启动 Traefik Docker Compose

进入放置 `compose.traefik.yml` 的目录：

```bash
cd /root/code/traefik-public/
```

在环境变量就绪且 `compose.traefik.yml` 放好后，运行：

```bash
docker compose -f compose.traefik.yml up -d
```

操作说明：

- `docker compose -f ... up -d` 会根据指定的 Compose 文件构建并启动容器（`-d` 表示后台运行）。
- 启动后可通过 `docker compose -f compose.traefik.yml ps` 查看运行状态，通过 `docker compose -f compose.traefik.yml logs -f` 查看日志，定位问题（例如证书申请失败、端口冲突等）。

## 部署 FastAPI 项目

在 Traefik 就绪后，你可以在远程服务器上使用 Docker Compose 部署 FastAPI 项目。

注意：你也可以提前跳到使用 GitHub Actions 的持续部署（下一节）。

### 复制代码到服务器

```bash
rsync -av --filter=":- .gitignore" ./ root@your-server.example.com:/root/code/app/
```

说明：`--filter=":- .gitignore"` 告诉 `rsync` 使用项目中的 `.gitignore` 规则来排除那些不该拷贝的文件（例如 Python 虚拟环境、IDE 的临时文件等）。

操作说明（复制代码）：

- 保持本地仓库是干净状态（commit 当前改动），再运行 `rsync`，这样你能保证服务器上的代码版本与本地一致。`rsync -a` 会递归并保留元数据；`-v` 提供更详细输出，便于排查。

### 环境变量

在部署前需要设置若干环境变量。

#### 生成安全的密钥

`.env` 中有些变量默认值为 `changethis`，你需要用安全的随机值替换它们。生成安全字符串的常用命令：

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

把输出复制并用作密码或密钥（例如 `POSTGRES_PASSWORD`、`SECRET_KEY`、`FIRST_SUPERUSER_PASSWORD` 等）。建议为不同用途生成不同的密钥。

#### 必要的环境变量示例

- 设置 `ENVIRONMENT`（环境），默认 `local`（开发），部署时一般用 `staging` 或 `production`：

```bash
export ENVIRONMENT=production
```

- 设置 `DOMAIN`，默认 `localhost`（开发），生产替换为你的域名：

```bash
export DOMAIN=fastapi-project.example.com
```

- 设置 `POSTGRES_PASSWORD`：

```bash
export POSTGRES_PASSWORD="changethis"
```

- 设置 `SECRET_KEY`（用于签名 token 等）：

```bash
export SECRET_KEY="changethis"
```

- 设置 `FIRST_SUPERUSER_PASSWORD`：

```bash
export FIRST_SUPERUSER_PASSWORD="changethis"
```

- 设置 `BACKEND_CORS_ORIGINS`，包含你的域名（示例使用了参数替换）:

```bash
export BACKEND_CORS_ORIGINS="https://dashboard.${DOMAIN?Variable not set},https://api.${DOMAIN?Variable not set}"
```

说明与建议：

- 上述 `export` 命令会在当前 shell 会话中生效。为了 Docker Compose 使用这些变量，你可以把它们写入到项目根目录下的 `.env` 文件，Docker Compose 会自动读取该文件中的键值对。
- 对于生产环境，务必使用随机、安全的 `POSTGRES_PASSWORD`、`SECRET_KEY` 和 `FIRST_SUPERUSER_PASSWORD`，不要使用默认值 `changethis`。
- `BACKEND_CORS_ORIGINS` 要包含前端与 API 所在的域名，以便允许浏览器端跨域请求。

#### 其他可选环境变量（简要说明）

- `PROJECT_NAME`：项目名称，在 API 文档和邮件中使用。
- `STACK_NAME`：Docker Compose 的 stack 名称，用于 labels 和项目命名（为不同环境使用不同值，例如将域名中的 `.` 替换为 `-`）。
- `FIRST_SUPERUSER`：首个超级管理员的邮箱。
- `SMTP_HOST` / `SMTP_USER` / `SMTP_PASSWORD` / `EMAILS_FROM_EMAIL`：用于发送邮件的 SMTP 配置（由邮件服务商提供）。
- `POSTGRES_SERVER` / `POSTGRES_PORT` / `POSTGRES_USER` / `POSTGRES_DB`：数据库连接配置；如果数据库在同一 Docker Compose 中，通常无需修改 `POSTGRES_SERVER`（默认 `db`）。
- `SENTRY_DSN`：Sentry 用于错误跟踪的 DSN（可选）。

## GitHub Actions 环境变量

以下环境变量主要供 GitHub Actions 使用：

- `LATEST_CHANGES`：用于 [latest-changes](https://github.com/tiangolo/latest-changes) Action，自动生成基于合并 PR 的发布说明。通常是一个个人访问令牌（personal access token），请阅读相应 Action 文档获取细节。
- `SMOKESHOW_AUTH_KEY`：用于发布代码覆盖率到 [Smokeshow](https://github.com/samuelcolvin/smokeshow) 的密钥（可选，按需配置）。

## 使用 Docker Compose 部署

有了环境变量后，可以使用 Docker Compose 部署：

```bash
cd /root/code/app/
docker compose -f compose.yml build
docker compose -f compose.yml up -d
```

说明：

- 在生产环境中通常不会使用 `compose.override.yml`（它常用于本地开发），因此这里显式指定只使用 `compose.yml`。`build` 会构建镜像，`up -d` 会在后台启动服务容器。

## 持续部署（CD）

你可以使用 GitHub Actions 自动部署项目。仓库中已经为 `staging` 和 `production` 配置了两个环境。

### 安装 GitHub Actions Runner（自托管 Runner）

- 在远程服务器上创建一个 `github` 用户：

```bash
sudo adduser github
```

- 将 `github` 用户加入 `docker` 组以允许其运行 Docker：

```bash
sudo usermod -aG docker github
```

- 切换到 `github` 用户（临时会话）：

```bash
sudo su - github
```

- 进入该用户的主目录并按官方指南安装自托管 runner（见官方文档）：

```bash
cd
# 按 GitHub 官方页面的步骤下载并配置 runner
```

安装成功后，官方文档会建议你运行一个命令来启动 runner。直接在终端启动的 runner 会在你断开连接后停止。要保证 runner 在系统启动后持续运行，可以将其安装为系统服务（在 `root` 下完成）：

```bash
exit   # 从 github 用户返回到上一个用户
sudo su
cd /home/github/actions-runner
./svc.sh install github
./svc.sh start
./svc.sh status
```

说明：

- `adduser github`：创建运行 runner 的专用用户，便于权限隔离。
- `usermod -aG docker github`：将该用户加入 `docker` 组，这样 runner 能够访问 Docker 套接字运行容器（避免直接运行带 root 权限的任务）。
- `./svc.sh install github` / `./svc.sh start`：将 runner 注册为系统服务并启动，这样它会随系统重启自动运行。

更多信息参见官方文档：配置自托管 runner 为服务。

### 配置 GitHub 环境（Environments）

部署工作流使用 GitHub 的 Environments（环境）功能来区分 `staging` 与 `production`，可以为不同环境配置 secrets 与保护规则（例如需要审批器、等待时间等）。在仓库设置中依次进入 **Settings** > **Environments**，创建 `staging` 和 `production` 环境。

### 设置 Secrets

为每个 GitHub Environment（`staging`、`production`）配置所需的 secrets（优先使用环境级别的 secrets，而非仓库级别的 secrets，以便范围更小、更安全）。

当前工作流期望如下 secrets：

- `DOMAIN_PRODUCTION`
- `DOMAIN_STAGING`
- `STACK_NAME_PRODUCTION`
- `STACK_NAME_STAGING`
- `EMAILS_FROM_EMAIL`
- `FIRST_SUPERUSER`
- `FIRST_SUPERUSER_PASSWORD`
- `POSTGRES_PASSWORD`
- `SECRET_KEY`
- `LATEST_CHANGES`
- `SMOKESHOW_AUTH_KEY`

说明：在 GitHub 仓库页面的 Settings → Environments → 选择环境 → Secrets 中新增这些键值对。

## GitHub Action 部署工作流

仓库的 `.github/workflows` 目录中已经包含用于 `staging` 与 `production` 的工作流。它们的触发方式示例：

- `staging`: 在推送（或合并）到 `master` 分支后触发。
- `production`: 在发布 release 后触发。

这两个工作流分别关联到对应的 GitHub Environment，所以部署会在仓库的 **Environments** 中可见，并会遵守你为该环境配置的保护规则（如需要审批）。

如果需要添加其它环境，可以参考现有工作流作为模板。

## 访问 URL

将 `fastapi-project.example.com` 替换为你的实际域名。

### Traefik 仪表盘

Traefik UI: `https://traefik.fastapi-project.example.com`

### 生产环境（Production）

Frontend: `https://dashboard.fastapi-project.example.com`

Backend API 文档: `https://api.fastapi-project.example.com/docs`

Backend API 基础 URL: `https://api.fastapi-project.example.com`

Adminer: `https://adminer.fastapi-project.example.com`

### 预发布/测试（Staging）

Frontend: `https://dashboard.staging.fastapi-project.example.com`

Backend API 文档: `https://api.staging.fastapi-project.example.com/docs`

Backend API 基础 URL: `https://api.staging.fastapi-project.example.com`

Adminer: `https://adminer.staging.fastapi-project.example.com`

---

完成说明：我已把原文翻译为中文并在每个关键操作点后加入了操作说明与命令示例。请查看同级目录下的 [deployment_CN.md](deployment_CN.md) 文件以确认内容是否达到你的期望，需要调整可告诉我具体偏好（例如更精简或更详尽）。
