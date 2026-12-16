# 贡献指南 (CONTRIBUTING.md)

感谢你对记忆引擎的兴趣！本指南帮助你快速上手贡献代码。

## 开发环境设置

```bash
# 1. Fork 仓库并克隆
git clone https://github.com/你的用户名/memory-engine.git
cd memory-engine

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖（含开发工具）
pip install -e ".[dev]"

# 4. 初始化数据库
python3 -c "from memory_server import _init_db; _init_db()"
```

## 代码风格

- **格式化工具**: Ruff (line-length=100)
- **类型检查**: mypy（CI 在 Python 3.12 上检查 `memory_server.py`、`config.py`、`validators.py`）
- **运行 lint**: `ruff check .` 和 `mypy memory_server.py config.py validators.py --ignore-missing-imports`

## 提交代码

```bash
# 1. 创建功能分支
git checkout -b feature/你的功能名

# 2. 提交遵循 Conventional Commits
git commit -m "feat: 添加 FAISS 写入失败回滚"
git commit -m "fix: 修复 conftest 测试污染问题"
git commit -m "docs: 更新 README 中的安装说明"

# 3. 推送并提交 PR
git push origin feature/你的功能名
```

### Commit 类型

| 类型 | 说明 | 示例 |
|------|------|------|
| `feat` | 新功能 | feat: 添加嵌入缓存 |
| `fix` | Bug 修复 | fix: 修复 FAISS 回滚逻辑 |
| `docs` | 文档变更 | docs: 更新部署说明 |
| `refactor` | 代码重构 | refactor: 简化 config 加载 |
| `test` | 测试相关 | test: 添加 LLM_TIMEOUT 范围检查 |
| `chore` | 构建/工具 | chore: 更新 CI 配置 |

## 测试

```bash
# 运行所有测试
pytest tests/ -v

# 带覆盖率
pytest tests/ --cov=. --cov-report=term-missing

# 只运行特定测试
pytest tests/test_memory_server.py -v -k "ingest"
```

> **说明：**
> - CI 运行完整 pytest 套件（Python 3.10–3.13）：通过 `PYTHONPATH` 注入离线 `sentence-transformers` stub，并设置 `DEEPSEEK_API_KEY=test-key`、`SKIP_API_KEY_CHECK=1`、`HF_HUB_OFFLINE=1`、`TRANSFORMERS_OFFLINE=1`、`EMBEDDING_LOCAL_ONLY=1`，因此无需联网或真实模型/API Key 即可跑完。具体命令见 `.github/workflows/ci.yml`。
> - Windows 上有 4 个依赖 POSIX 权限位的配置测试会自动 skip（`@pytest.mark.skipif(os.name == "nt")`），其余测试照常运行。
> - CI 目前以 `--cov-fail-under=0` 生成覆盖率报告并上传 Codecov，不设强制覆盖率门槛。

## 提交 PR 检查清单

- [ ] 代码通过 `ruff check .`
- [ ] 类型检查通过 `mypy memory_server.py config.py validators.py --ignore-missing-imports`
- [ ] 所有测试通过 `pytest tests/ -v`
- [ ] 在 `CHANGELOG.md` 的 `[Unreleased]` 段记录变更
- [ ] 发布新版本时按 SemVer 同步更新 `pyproject.toml`、`CHANGELOG.md` 与相关文档中的版本号（注意发行包名 `memory-engine-mcp` 与命令名 `memory-engine` 的区别）

### 代码审查清单

审查者请检查：
- [ ] 是否有新的 SQL 注入风险（所有查询是否使用参数化）
- [ ] 是否有未处理的异常（关键路径是否有 try/except）
- [ ] 类型注解是否完整（特别是公共函数）
- [ ] 是否补充或更新了对应测试
- [ ] 文档是否同步更新
- [ ] 是否有硬编码路径或密钥
- [ ] 日志是否脱敏（敏感信息是否被过滤）
- [ ] 是否有重复代码（可提取到 utils.py）

## 开发流程

1. **Issue 驱动**: 先在 Issues 中讨论功能/缺陷
2. **分支开发**: 每个功能一个分支
3. **小步提交**: 每次提交解决一个明确问题
4. **PR 审查**: 欢迎提交 PR，由维护者审查后合并
5. **合并**: Squash merge 保持主分支整洁

## 四层记忆架构

贡献前请了解四层记忆架构的设计原则：

| 层 | 用途 | 写入触发 |
|----|------|----------|
| Memory Tree | 外部数据（飞书/文件/DB） | auto_fetch / 手动导入 |
| 偏好记忆 | 用户纠正的规则 | 用户说"应该用 X" |
| 纠错记忆 | 犯过的错误 | 用户指出错误 |
| 知识图谱 | 实体关系 | 自动提取 + 手动添加 |

## 问题反馈

- **Bug**: 请提供复现步骤、错误日志、环境信息
- **功能建议**: 请描述使用场景和预期行为
- **安全问题**: 请私信维护者，不要公开 Issue

## 许可证

本项目采用 MIT 许可证。贡献代码即表示同意按 MIT 许可证发布。
