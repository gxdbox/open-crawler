# 🏭 58同城厂房爬虫

一个基于快代理IP和DrissionPage的58同城厂房出租信息爬虫。

## ✨ 特性

- 🚀 **绕过反爬**：使用快代理IP + 浏览器自动化
- 📊 **结构化数据**：自动提取标题、价格、面积
- 📝 **日报生成**：自动生成Markdown格式日报
- 💾 **JSON导出**：支持数据导出

## 📋 前置要求

- Python 3.8+
- 快代理账号（[购买地址](https://www.kuaidaili.com)）

## 🔧 安装

```bash
# 克隆仓库
git clone https://github.com/your-username/factory-crawler.git
cd factory-crawler

# 安装依赖
pip install DrissionPage requests beautifulsoup4 lxml

# 安装浏览器（如果没有）
playwright install chromium
```

## ⚙️ 配置

1. 复制配置模板：
```bash
cp config.template.py config.py
```

2. 编辑 `config.py`，填入你的快代理API信息：
```python
KUAIDAILI_SECRET_ID = "your_secret_id"
KUAIDAILI_SIGNATURE = "your_signature"
```

3. 在快代理控制台添加服务器IP到白名单

## 🚀 使用

```bash
# 运行爬虫
python factory_crawler.py

# 爬取多页
python -c "from factory_crawler import crawl_factory, generate_report; r = crawl_factory(pages=3); print(generate_report(r))"
```

## 📁 项目结构

```
factory-crawler/
├── factory_crawler.py      # 主爬虫脚本
├── config.template.py      # 配置模板
├── config.py               # 配置文件（不提交）
├── README.md               # 说明文档
└── .gitignore              # Git忽略文件
```

## 📊 输出示例

```json
[
  {
    "title": "独门独院厂房出租",
    "price": "0.8元/㎡/天",
    "area": "1000㎡",
    "source": "58同城",
    "url": "https://sh.58.com/...",
    "crawl_time": "2026-03-26T13:00:00"
  }
]
```

## ⚠️ 注意事项

1. **代理白名单**：必须在快代理控制台添加服务器IP白名单
2. **请求频率**：建议每次请求间隔3秒以上
3. **数据用途**：仅供学习研究，请遵守网站robots.txt

## 📄 License

MIT License

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

⭐ 如果这个项目对你有帮助，请给个Star！