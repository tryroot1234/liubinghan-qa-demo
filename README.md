# Playwright + Pytest 自动化测试演示项目

> 一个体现工程化实践 UI + API 双栈自动化测试项目，基于 Page Object 模式分层设计，支持 Allure 报告与 GitHub Actions CI。

## 项目背景

本项目演示如何用 **pytest + Playwright** 搭建一套可维护、可扩展的自动化测试工程，覆盖 Web UI 与 API 接口两类场景。

- **UI 被测站点**：[Swag Labs](https://www.saucedemo.com)（公开 demo 电商站点）
- **API 被测服务**：[dummyjson.com](https://dummyjson.com)（公开电商模拟 API，无需 Key）

## 技术栈

| 维度 | 选型 |
|------|------|
| 测试框架 | pytest 8.x |
| 浏览器驱动 | Playwright 1.49 |
| pytest-playwright | 0.6.2（提供 fixture） |
| 测试报告 | Allure + pytest-html |
| 并行执行 | pytest-xdist |
| API 客户端 | requests |
| CI | GitHub Actions |

## 目录结构

```
playwright_pytest_demo/
├── pages/                       # Page Object 层
│   ├── base_page.py             # 页面基类：通用操作与断言封装
│   ├── login_page.py            # 登录页
│   ├── products_page.py         # 商品列表页
│   └── cart_page.py             # 购物车页
├── api/
│   └── dummyjson_client.py     # API 测试客户端（dummyjson.com）
├── tests/                       # 测试用例层
│   ├── test_login.py            # 登录测试（5个用例）
│   ├── test_shopping.py         # 购物流程测试（4个用例）
│   └── test_api.py              # API 接口测试（10个用例）
├── data/
│   └── test_data.py             # 测试数据集中管理
├── utils/
│   └── logger.py                # 统一日志工具
├── conftest.py                  # pytest 全局 fixtures
├── pytest.ini                   # pytest 配置
├── requirements.txt             # 依赖清单
├── .github/workflows/ci.yml     # GitHub Actions CI
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
# 建议使用虚拟环境
python -m venv .venv
source .venv/bin/activate        # Linux/Mac
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt

# 安装 Playwright 浏览器内核（首次必装）
python -m playwright install chromium
```

### 2. 运行测试

```bash
# 运行全部测试（headless 模式）
pytest

# 只跑冒烟用例
pytest -m smoke

# 只跑 UI 测试
pytest -m ui

# 只跑 API 测试
pytest -m api

# 本地调试（看着浏览器跑）
pytest --headed

# 并行执行
pytest -n auto

# 指定浏览器
pytest --browser=firefox
```

### 3. 查看报告

```bash
# HTML 报告（自动生成于 reports/report.html）
# 运行后直接打开

# Allure 报告（需先安装 allure 命令行工具）
allure serve allure-results
```

## 工程化亮点

### 1. Page Object 分层
- `pages/` 下每个页面对应一个 Page Object 类，封装元素定位器与业务操作
- 测试用例只调用页面对象的方法，不直接接触底层 API，元素变更时只改一处
- `BasePage` 抽象通用操作（点击、输入、断言），子类只关注自身特有逻辑

### 2. 数据驱动
- 测试数据集中在 `data/test_data.py`，与用例分离
- 多账号、多场景通过数据字典遍历，避免硬编码

### 3. 测试标记体系
通过 `pytest.ini` 注册标记，支持按维度筛选执行：
- `@pytest.mark.smoke` — 冒烟测试
- `@pytest.mark.regression` — 回归测试
- `@pytest.mark.ui` / `@pytest.mark.api` — 按测试类型
- `@pytest.mark.slow` — 耗时用例

### 4. Allure 报告集成
- 每个用例带 `@allure.epic/feature/story/title` 元数据，报告层次清晰
- 用例内部用 `with allure.step()` 划分步骤，失败时精确定位
- 失败自动截图并附加到报告（见 `conftest.py`）

### 5. 失败自动截图
`conftest.py` 中的 `pytest_runtest_makereport` 钩子：用例失败时自动截全屏 + 保存页面源码，附加到 Allure 报告，离线也能排查。

### 6. CI 集成
`.github/workflows/ci.yml` 配置 GitHub Actions：
- push / PR 自动触发
- 安装依赖 + 浏览器 + 跑测试 + 上传报告产物
- 矩阵策略支持多浏览器扩展

### 7. 独立 fixture 设计
- `page` fixture：基于 pytest-playwright，每用例独立浏览器上下文，互不污染
- `api_client` fixture：session 级 API 客户端复用，减少连接开销
- `base_page_ui` fixture：自动打开 UI 首页，用例直接进入业务

## 用例统计

| 模块 | 用例数 | 覆盖场景 |
|------|--------|----------|
| 登录测试 | 5 | 正常登录、负向登录、锁定用户、空值校验、登出 |
| 购物流程 | 4 | 商品列表、加购、完整下单、购物车管理 |
| API 测试 | 10 | 用户CRUD、登录认证、商品查询、404边界、延迟性能 |
| **合计** | **19** | — |

## 从 RobotFramework 迁移说明

本项目作者此前使用 Python + RobotFramework，迁移到 pytest + Playwright 的核心思路：

| 维度 | RobotFramework | pytest + Playwright |
|------|----------------|---------------------|
| 元素定位 | 关键字驱动 | Page Object 模式 |
| 用例组织 | .txt/.robot 资源文件 | .py 测试函数 |
| 数据驱动 | 数据表 + Template | @pytest.mark.parametrize |
| 报告 | Robot内置 + RobotLogs | Allure（生态更丰富） |
| 编程能力 | 关键字封装 | 纯 Python，灵活度更高 |
| CI集成 | 需额外配置 | 原生支持，生态成熟 |

底层自动化设计思路（PO模式、数据驱动、分层架构、CI集成）完全相通，迁移主要是语法与API差异。

## License

MIT
