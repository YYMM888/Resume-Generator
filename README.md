# Resume Generator

基于 Typst 的简历生成器 —— 通过 YAML 文件一键生成专业 PDF 简历。

## 特性

- **YAML 驱动**：用简洁的 YAML 格式描述简历内容
- **多模板支持**：内置 `classic`（经典）和 `modern`（现代）两种模板
- **字段校验**：自动检查必填字段，提供清晰错误提示
- **跨平台**：支持 Windows / macOS / Linux

## 环境要求

- Python 3.10+
- [Typst CLI](https://github.com/typst/typst/releases)

## 安装

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Typst CLI
# Windows:
winget install --id Typst.Typst
# macOS:
brew install typst
# Linux:
cargo install typst-cli
```

## 使用方法

### 生成 PDF

```bash
python main.py build examples/sample.yaml
```

指定模板和输出路径：

```bash
python main.py build examples/sample.yaml -t modern -o output/resume.pdf
```

### 查看可用模板

```bash
python main.py list-templates
```

### 验证 YAML 文件

```bash
python main.py validate examples/sample.yaml
```

## 项目结构

```
├── main.py                 # 入口文件
├── src/
│   ├── __init__.py
│   ├── cli.py              # CLI 命令定义
│   ├── parser.py           # YAML 解析与校验
│   ├── renderer.py         # Jinja2 模板渲染
│   └── compiler.py         # Typst PDF 编译
├── templates/
│   ├── classic.typ.j2      # 经典模板
│   └── modern.typ.j2       # 现代模板
├── examples/
│   ├── sample.yaml         # 完整示例简历
│   └── minimal.yaml        # 最小示例简历
├── tests/
│   ├── test_parser.py
│   ├── test_renderer.py
│   └── test_compiler.py
├── requirements.txt
└── README.md
```

## YAML 简历格式

```yaml
name: "姓名"

contact:
  email: your@email.com       # 必填
  phone: "+86 138-0000-0000"  # 可选
  location: "City, Country"   # 可选
  website: "https://..."      # 可选
  github: username            # 可选
  linkedin: username          # 可选

summary: "个人简介..."         # 可选

experience:                    # 可选
  - company: "公司名"
    position: "职位"
    date: "2022 - Present"
    location: "城市"
    highlights:
      - "工作成果 1"
      - "工作成果 2"

education:                     # 必填
  - institution: "学校名"
    degree: "学位"
    date: "2016 - 2020"
    gpa: "3.8/4.0"
    highlights:
      - "奖项或成就"

skills:                        # 可选
  - category: "分类名"
    items: ["技能1", "技能2"]

projects:                      # 可选
  - name: "项目名"
    tech: "技术栈"
    date: "2023"
    description: "项目描述"
    highlights:
      - "亮点 1"

certifications:                # 可选
  - name: "证书名"
    issuer: "颁发机构"
    date: "2023"

languages:                     # 可选
  - name: "中文"
    level: "母语"
```

## 运行测试

```bash
pytest tests/ -v
```

## 自定义模板

在 `templates/` 目录下创建 `your_template.typ.j2` 文件，使用 Jinja2 语法编写 Typst 模板。模板中可用变量与 YAML 字段一一对应。使用 `{{ value | typst_escape }}` 过滤器转义特殊字符。

然后通过 `-t your_template` 参数使用：

```bash
python main.py build resume.yaml -t your_template
```

## 错误处理

| 错误场景 | 提示信息 |
|---------|---------|
| YAML 格式错误 | `YAML format error: ...` |
| 缺少必填字段 | `Missing required field: 'xxx'` |
| Typst 未安装 | 提供各平台安装指南 |
| 编译失败 | 显示 Typst 编译器错误详情 |
| 模板不存在 | 列出可用模板名称 |
# Resume-Generator
