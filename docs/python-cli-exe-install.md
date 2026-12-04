# 将 Python 代码安装为可执行命令

本文说明如何把一个 Python 脚本变成可在终端任意目录直接调用的命令。

---

## 1. 原理

Python 没有“编译成 binary”这一步，安装为命令本质是：

```
pyproject.toml 中声明 entry point
        ↓
uv sync 在安装时生成一个包装脚本
        ↓
脚本第一行 shebang 指向虚拟环境的 python
        ↓
脚本 import 安装的模块并调用 main()
```

生成的包装脚本结构为 `node_modules` 风格，由 setuptools 生成：

```python
#!/path/to/project/.venv/bin/python
# -*- coding: utf-8 -*-
import sys
from aishell import main

if __name__ == "__main__":
    sys.exit(main())
```

**“安装为命令” = 声明入口 + 生成包装脚本 + 放进 PATH**。

---

## 2. 前置条件

| 条件                                          | 说明                  |
| :-------------------------------------------- | :-------------------- |
| 代码里有 `main()` 函数                        | entry point 要指向它  |
| `main()` 有 `if __name__ == "__main__":` 入口 | 支持本地直接运行      |
| 使用 `uv` 管理项目                            | 本文命令基于 uv 0.13+ |
| 有 `pyproject.toml`                           | 没有就 `uv init` 生成 |

最小的 `main()` 结构：

```python
def main() -> None: ...


if __name__ == "__main__":
    main()
```

---

## 3. Step 1：让文件可被导入

entry point 的值必须是**合法的 Python 模块路径**。

### 关键规则

| 要求                             | 说明                                      |
| :------------------------------- | :---------------------------------------- |
| 模块名只能包含字母、数字、下划线 | `ai-shell`**不能作为模块名**              |
| 命令名可以带横杠                 | `[project.scripts]` 左边随便写            |
| 目录名作为包名时需合法           | 若目录被当作包，需 `__init__.py` 且无横杠 |

---

## 4. Step 2：配置 pyproject.toml

### 4.1 最简可用版本

适用于：整个程序就是一个 `.py` 文件，放在 `src/` 或 `src/某个目录/` 下。

```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[tool.setuptools]
packages = []
py-modules = ["aishell"]

[tool.setuptools.package-dir]
"" = "src/pydantic-demo"

[project.scripts]
ash = "aishell:main"
```

**每一段的作用：**

| 配置                                     | 作用                             | 缺失的后果                         |
| :--------------------------------------- | :------------------------------- | :--------------------------------- |
| `[build-system]`                         | 指定构建后端                     | 安装时报“缺少构建后端”             |
| `packages = []`                          | 关闭自动包收集                   | 会把不合法的目录当包收集，构建失败 |
| `py-modules = ["aishell"]`               | 声明 `aishell.py` 是顶层模块     | `import aishell` 失败              |
| `package-dir "" = "..."`                 | 告诉构建后端去哪个目录找上述模块 | 默认去项目根找，找不到文件         |
| `[project.scripts] ash = "aishell:main"` | 生成名为 `ash` 的命令            | 安装后没有命令                     |

### 4.2 标准包结构

适用于：以后要拆成多个模块，或会被其他代码 import。

```
src/
└── aishell/
    ├── __init__.py
    ├── cli.py        # 含 main()
    └── utils.py
```

```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]

[project.scripts]
ash = "aishell.cli:main"
```

| 特点                   | 说明                                         |
| :--------------------- | :------------------------------------------- |
| 不需要写 `py-modules`  | `packages.find` 自动发现 `src/` 下所有合法包 |
| 不需要写 `package-dir` | `where = ["src"]` 已经指定了根               |
| 要求有 `__init__.py`   | 显式标记为包，构建和运行行为一致             |
| 包名合法               | `aishell`、`aishell.cli` 都能 import         |

---

## 5. Step 3：安装

### 5.1 只在项目虚拟环境里可用

```bash
cd /home/ecarx/Code/sitjac/ai-agent
uv sync
```

成功后：

```bash
.venv/bin/ash
```

### 5.2 全局可用（推荐）

```bash
uv tool install --editable .
```

`--editable` 表示**源码改动立即生效**，无需每次重装。

成功输出：

```
Installed 1 executable: ash
```

生成位置：

```
~/.local/bin/ash -> ~/.local/share/uv/tools/ai-agent/bin/ash
```

确认 `~/.local/bin` 在 PATH 中：

```bash
echo $PATH | tr ':' '\n' | grep "$HOME/.local/bin"
```

如果没有，把下面这行加到 `~/.zshrc` 或 `~/.bashrc`：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

### 5.3 修改配置后重装

改动了 `pyproject.toml` 之后：

```bash
uv sync --reinstall-package ai-agent
uv tool install --editable . --force
```

---

## 6. Step 4：验证

```bash
# 1. 命令能找到
which ash

# 2. 在项目外能运行
cd ~ && ash

# 3. 检查生成的包装脚本内容
head -5 "$(readlink -f ~/.local/bin/ash)"
```

---

## 7. 三种项目结构示例

### 示例 A：单文件在项目根

```
myproject/
├── pyproject.toml
└── cli.py
```

```toml
[tool.setuptools]
packages = []
py-modules = ["cli"]

[project.scripts]
mytool = "cli:main"
```

### 示例 B：单文件在 src 子目录

```
ai-agent/
├── pyproject.toml
└── src/pydantic-demo/aishell.py
```

```toml
[tool.setuptools]
packages = []
py-modules = ["aishell"]

[tool.setuptools.package-dir]
"" = "src/pydantic-demo"

[project.scripts]
ash = "aishell:main"
```

### 示例 C：标准包结构

```
ai-agent/
├── pyproject.toml
└── src/aishell/
    ├── __init__.py
    └── cli.py
```

```toml
[tool.setuptools.packages.find]
where = ["src"]

[project.scripts]
ash = "aishell.cli:main"
```

三种方案在功能上等价，区别在于**未来扩展的便利性**和**能否被 `import`**。

---

## 8. 常见错误

### `ModuleNotFoundError: No module named 'aishell'`

**原因**：`package-dir` 指向的目录里没有这个模块，或 `py-modules` 没声明。

**排查**：

```bash
# 直接问 Python 能不能找到
uv run python -c "import aishell; print(aishell.__file__)"
```

如果找不到，检查 `py-modules` 的拼写与 `package-dir` 的路径。

### `SyntaxError: invalid syntax`（在 import 时）

**原因**：模块名里出现了横杠。`from pydantic-demo import ...` 被 Python 解析成减法。

**解决**：模块名改成下划线；横杠只用于 `[project.scripts]` 左边的命令名。

### 安装后 `ash` 命令不存在

**排查顺序**：

1. `ls .venv/bin/ | grep ash` —— 虚拟环境里有没有生成；
2. `ls ~/.local/bin/ | grep ash` —— 全局符号链接有没有生成；
3. `which ash` —— PATH 里能不能找到；
4. 检查 `~/.local/bin` 是否在 `$PATH` 中。

### `is already installed` 提示

加 `--force`：

```bash
uv tool install --editable . --force
```

### 改了 `pyproject.toml` 但行为没变

editable 模式下**代码**改动自动生效，但**构建配置**（`package-dir`、`py-modules`、`scripts`）改动不会：

```bash
uv sync --reinstall-package ai-agent
uv tool install --editable . --force
```

---

## 9. 原理补充

很多人以为“安装后就有可执行文件了”。实际上：

| 问题                         | 答案                                           |
| :--------------------------- | :--------------------------------------------- |
| 能给没有 Python 的机器用吗？ | **不能**。它依赖 shebang 里写死的解释器        |
| 拷到别的目录能用吗？         | 不能。shebang 是绝对路径                       |
| 和 C++ 可执行文件的区别      | C++ 是机器码；Python 命令是“文本脚本 + 解释器” |

**真正要生成不依赖 Python 的二进制**，用打包工具：

```bash
uv add --dev pyinstaller
uv run pyinstaller --onefile src/pydantic-demo/aishell.py
```

代价：体积几十到上百 MB、启动要解压、部分动态加载行为不兼容。
