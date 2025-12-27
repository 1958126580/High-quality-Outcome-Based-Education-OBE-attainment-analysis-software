# 贡献指南

感谢您有兴趣为 OBE 成果导向教育分析系统做出贡献！本文档提供了参与项目开发的指南。

## 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发流程](#开发流程)
- [提交规范](#提交规范)
- [代码规范](#代码规范)
- [Pull Request 流程](#pull-request-流程)
- [问题反馈](#问题反馈)

---

## 行为准则

参与本项目即表示您同意遵守我们的行为准则：

- **尊重**：尊重所有参与者，不论其经验水平
- **包容**：欢迎来自不同背景的贡献者
- **建设性**：提供建设性的反馈和建议
- **专业**：保持专业、友好的交流态度

---

## 如何贡献

### 贡献类型

我们欢迎以下类型的贡献：

- **Bug 修复**：修复已知问题
- **新功能**：添加新功能
- **文档**：改进文档
- **测试**：增加测试覆盖
- **性能**：优化性能
- **翻译**：国际化支持

### 开始之前

1. **检查现有 Issue**：确认问题是否已被报告或功能是否已在开发
2. **创建 Issue**：对于重大变更，先创建 Issue 讨论
3. **阅读文档**：熟悉项目结构和开发指南

---

## 开发流程

### 1. Fork 仓库

点击 GitHub 页面右上角的 "Fork" 按钮。

### 2. 克隆仓库

```bash
git clone https://github.com/YOUR_USERNAME/obe-attainment-analysis.git
cd obe-attainment-analysis
```

### 3. 添加上游远程仓库

```bash
git remote add upstream https://github.com/your-org/obe-attainment-analysis.git
```

### 4. 创建分支

```bash
# 从最新的 main 分支创建
git checkout main
git pull upstream main
git checkout -b feature/your-feature-name
```

### 5. 设置开发环境

```bash
# 后端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 前端
cd frontend
npm install
```

### 6. 开发

进行您的修改，确保：
- 代码符合项目规范
- 添加必要的测试
- 更新相关文档

### 7. 运行测试

```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm test
```

### 8. 提交变更

```bash
git add .
git commit -m "feat(module): add feature description"
```

### 9. 推送分支

```bash
git push origin feature/your-feature-name
```

### 10. 创建 Pull Request

在 GitHub 上创建 PR，填写必要信息。

---

## 提交规范

我们使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范。

### 格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### 类型（type）

| 类型 | 描述 |
|------|------|
| `feat` | 新功能 |
| `fix` | Bug 修复 |
| `docs` | 文档更新 |
| `style` | 代码格式（不影响逻辑） |
| `refactor` | 重构（既不是新功能也不是修复） |
| `perf` | 性能优化 |
| `test` | 添加测试 |
| `chore` | 构建过程或辅助工具的变动 |

### 范围（scope）

- `api` - API 相关
- `ui` - 前端界面
- `db` - 数据库
- `auth` - 认证授权
- `analysis` - OBE 分析
- `docs` - 文档

### 示例

```bash
# 新功能
feat(analysis): add trend analysis endpoint

# Bug 修复
fix(auth): resolve token refresh race condition

# 文档
docs(api): update CLO analysis examples

# 重构
refactor(db): optimize query performance for large datasets
```

---

## 代码规范

### Python

- 遵循 [PEP 8](https://pep8.org/)
- 使用 [Black](https://black.readthedocs.io/) 格式化
- 使用 [isort](https://pycqa.github.io/isort/) 排序导入
- 使用类型注解
- 编写 docstring

```python
def calculate_attainment(
    scores: List[float],
    threshold: float = 60.0
) -> Optional[float]:
    """
    计算达成度。

    Args:
        scores: 学生成绩列表
        threshold: 达标阈值

    Returns:
        达成度值，如果无有效数据则返回 None

    Example:
        >>> calculate_attainment([80, 70, 90], 60.0)
        0.8
    """
    if not scores:
        return None
    return sum(1 for s in scores if s >= threshold) / len(scores)
```

### TypeScript/React

- 使用 [ESLint](https://eslint.org/) + [Prettier](https://prettier.io/)
- 优先使用函数组件和 Hooks
- 使用 TypeScript 严格模式
- 组件使用 PascalCase 命名

```typescript
interface AttainmentCardProps {
  value: number;
  target: number;
  label: string;
}

export const AttainmentCard: React.FC<AttainmentCardProps> = ({
  value,
  target,
  label
}) => {
  const isMet = value >= target;

  return (
    <div className={`card ${isMet ? 'success' : 'warning'}`}>
      <h3>{label}</h3>
      <p>{(value * 100).toFixed(1)}%</p>
    </div>
  );
};
```

### 代码质量检查

```bash
# Python
black backend/
isort backend/
flake8 backend/
mypy backend/

# TypeScript
npm run lint
npm run type-check
```

---

## Pull Request 流程

### PR 标题格式

与提交信息格式相同：

```
feat(analysis): add cohort comparison feature
```

### PR 描述模板

```markdown
## 描述

简要描述此 PR 的变更内容。

## 变更类型

- [ ] Bug 修复
- [ ] 新功能
- [ ] 破坏性变更
- [ ] 文档更新

## 相关 Issue

Closes #123

## 测试说明

描述如何测试这些变更。

## 检查清单

- [ ] 代码遵循项目规范
- [ ] 添加了必要的测试
- [ ] 所有测试通过
- [ ] 更新了相关文档
- [ ] 提交信息符合规范
```

### 审核流程

1. **自动检查**：CI 运行测试和代码检查
2. **代码审核**：至少一位维护者审核
3. **讨论反馈**：回应审核意见
4. **合并**：审核通过后合并到 main

---

## 问题反馈

### Bug 报告

创建 Issue 时请包含：

- **环境信息**：操作系统、Python/Node 版本等
- **复现步骤**：详细的复现步骤
- **期望行为**：您期望发生什么
- **实际行为**：实际发生了什么
- **错误日志**：相关的错误信息
- **截图**：如果适用

### 功能请求

创建 Issue 时请包含：

- **问题描述**：当前的问题或痛点
- **解决方案**：您建议的解决方案
- **替代方案**：考虑过的其他方案
- **附加信息**：任何其他相关信息

---

## 获取帮助

如有问题：

- **GitHub Discussions**：一般性讨论和问题
- **Issue Tracker**：Bug 报告和功能请求
- **邮件**：dev@obe-system.edu

---

## 致谢

感谢所有为项目做出贡献的开发者！

<p align="center">
  <a href="https://github.com/your-org/obe-attainment-analysis/graphs/contributors">
    贡献者列表
  </a>
</p>

---

<p align="center">
  <sub>版权所有 © 2024 OBE分析团队</sub>
</p>
