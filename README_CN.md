# Full Stack FastAPI 模板
测试
<a href="https://github.com/fastapi/full-stack-fastapi-template/actions?query=workflow%3A%22Test+Docker+Compose%22" target="_blank"><img src="https://github.com/fastapi/full-stack-fastapi-template/workflows/Test%20Docker%20Compose/badge.svg" alt="Test Docker Compose"></a>
<a href="https://github.com/fastapi/full-stack-fastapi-template/actions?query=workflow%3A%22Test+Backend%22" target="_blank"><img src="https://github.com/fastapi/full-stack-fastapi-template/workflows/Test%20Backend/badge.svg" alt="Test Backend"></a>
<a href="https://coverage-badge.samuelcolvin.workers.dev/redirect/fastapi/full-stack-fastapi-template" target="_blank"><img src="https://coverage-badge.samuelcolvin.workers.dev/fastapi/full-stack-fastapi-template.svg" alt="Coverage"></a>

## 技术栈与功能

- ⚡ 使用 [**FastAPI**](https://fastapi.tiangolo.com) 作为后端 Python API。
  - 🧰 使用 [SQLModel](https://sqlmodel.tiangolo.com) 作为 Python 与 SQL 数据库交互的 ORM。
  - 🔍 使用 [Pydantic](https://docs.pydantic.dev)（由 FastAPI 使用）进行数据验证和设置管理。
  - 💾 使用 [PostgreSQL](https://www.postgresql.org) 作为数据库。
- 🚀 前端使用 [React](https://react.dev)。
  - 💃 使用 TypeScript、hooks、[Vite](https://vitejs.dev) 及现代前端工具。
  - 🎨 使用 [Tailwind CSS](https://tailwindcss.com) 和 [shadcn/ui](https://ui.shadcn.com) 构建组件。
  - 🤖 自动生成的前端客户端。
  - 🧪 使用 [Playwright](https://playwright.dev) 进行端到端测试。
  - 🦇 支持暗黑模式。
- 🐋 使用 [Docker Compose](https://www.docker.com) 用于开发与生产环境。
- 🔒 默认提供安全的密码哈希。
- 🔑 使用 JWT（JSON Web Token）进行认证。
- 📫 基于邮件的密码找回功能。
- 📬 开发环境中使用 [Mailcatcher](https://mailcatcher.me) 做本地邮件测试。
- ✅ 使用 [Pytest](https://pytest.org) 进行测试。
- 📞 使用 [Traefik](https://traefik.io) 作为反向代理 / 负载均衡器。
- 🚢 提供基于 Docker Compose 的部署说明，包括如何设置前端的 Traefik 代理以处理自动 HTTPS 证书。
- 🏭 基于 GitHub Actions 的 CI（持续集成）和 CD（持续部署）。

### 仪表板 登录

[![API docs](img/login.png)](https://github.com/fastapi/full-stack-fastapi-template)

### 仪表板 - 管理

[![API docs](img/dashboard.png)](https://github.com/fastapi/full-stack-fastapi-template)

### 仪表板 - 项目项

[![API docs](img/dashboard-items.png)](https://github.com/fastapi/full-stack-fastapi-template)

### 仪表板 - 暗黑模式

[![API docs](img/dashboard-dark.png)](https://github.com/fastapi/full-stack-fastapi-template)

### 交互式 API 文档

[![API docs](img/docs.png)](https://github.com/fastapi/full-stack-fastapi-template)

## 如何使用

你可以直接 **fork 或 clone** 本仓库并按原样使用。

✨ 它可以开箱即用。 ✨

### 在私有仓库中使用

如果你想使用私有仓库，GitHub 不允许直接 fork 并修改可见性，但你可以：

- 创建一个新的 GitHub 仓库，例如 `my-full-stack`。
- 手动克隆本仓库，并把目标目录命名为你想要的项目名，例如 `my-full-stack`：

```bash
git clone git@github.com:fastapi/full-stack-fastapi-template.git my-full-stack
```

- 进入新目录：

```bash
cd my-full-stack
```

- 将新的远程仓库地址设置为你的仓库（从 GitHub 拷贝）：

```bash
git remote set-url origin git@github.com:octocat/my-full-stack.git
```

- 添加原模板仓库为另一个远程，以便日后获取更新：

```bash
git remote add upstream git@github.com:fastapi/full-stack-fastapi-template.git
```

- 推送代码到你的仓库：

```bash
git push -u origin master
```

### 从原始模板更新

克隆并修改后，若想从模板获取最新改动：

- 确保已把原仓库添加为 `upstream` 远程。

```bash
git remote -v

origin    git@github.com:octocat/my-full-stack.git (fetch)
origin    git@github.com:octocat/my-full-stack.git (push)
upstream    git@github.com:fastapi/full-stack-fastapi-template.git (fetch)
upstream    git@github.com:fastapi/full-stack-fastapi-template.git (push)
```

- 拉取最新改动但不自动合并提交：

```bash
git pull --no-commit upstream master
```

这会下载最新改动但不自动提交，让你先检查再合并。

- 若出现冲突，请在编辑器中解决冲突。
- 解决完成后提交更改：

```bash
git merge --continue
```

### 配置

你可以更新 `.env` 文件中的配置来自定义项目设置。

在部署前，至少请更改以下值：

- `SECRET_KEY`
- `FIRST_SUPERUSER_PASSWORD`
- `POSTGRES_PASSWORD`

建议通过环境变量（如 CI/CD secrets）注入这些敏感值。

阅读 [deployment.md](./deployment.md) 获取更多详情。

### 生成密钥

某些 `.env` 中的环境变量默认值为 `changethis`，你需要替换为安全的密钥，可以运行：

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

拷贝输出并作为密钥使用。

## 使用 Copier 生成项目（可选）

本仓库也支持使用 [Copier](https://copier.readthedocs.io) 来生成新项目，它会复制文件、询问配置并更新 `.env` 文件。

### 安装 Copier

```bash
pip install copier
```

如果你使用 `pipx`：

```bash
pipx install copier
```

或者直接使用 `pipx run` 运行而无需安装：

```bash
pipx run copier copy https://github.com/fastapi/full-stack-fastapi-template my-awesome-project --trust
```

`--trust` 用于允许执行 post-creation 脚本以更新 `.env` 文件。

### Copier 输入变量

Copier 会询问一些配置项，常见默认值如下：

- `project_name`: (默认: "FastAPI Project") 显示在 API 文档中的项目名（存于 `.env`）。
- `stack_name`: (默认: "fastapi-project") 用于 Docker Compose 标签和项目名（无空格或点）。
- `secret_key`: (默认: "changethis") 项目密钥，建议替换。
- `first_superuser`: (默认: "admin@example.com") 初始管理员邮箱。
- `first_superuser_password`: (默认: "changethis") 初始管理员密码，建议替换。
- `smtp_host`, `smtp_user`, `smtp_password`: SMTP 配置，可在 `.env` 中设置。
- `emails_from_email`: (默认: "info@example.com") 发送邮件时的发件地址。
- `postgres_password`: (默认: "changethis") PostgreSQL 密码，建议替换。
- `sentry_dsn`: (默认: "") 若使用 Sentry，可配置 DSN。

## 后端开发

后端文档： [backend/README.md](./backend/README.md)。

## 前端开发

前端文档： [frontend/README.md](./frontend/README.md)。

## 生产部署

部署文档： [deployment.md](./deployment.md)。

（说明：生产部署涵盖使用 Docker Compose、Traefik 反向代理与自动 HTTPS、生产环境 `.env`/密钥管理、服务启动顺序与注意事项。）

## 本地开发

开发文档： [development.md](./development.md)。

（说明：包括使用 Docker Compose、本地域名配置、`.env` 配置等本地开发流程、邮件捕捉、热重载与测试运行等。）

## 发布说明

查看文件： [release-notes.md](./release-notes.md)。

## 许可证

Full Stack FastAPI Template 使用 MIT 许可证。

---

翻译说明：
- 本文件为 `README.md` 的中文翻译版本，保留原文中的链接和图片引用。
- 如果你希望我保留更接近原文的技术术语（例如保留英文词汇）或做更详细的逐段注释，请告诉我具体偏好。