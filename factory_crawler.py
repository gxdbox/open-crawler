#!/usr/bin/env python3.11
"""
58同城厂房爬虫
使用快代理IP + DrissionPage浏览器绕过反爬

作者：小帅
GitHub：https://github.com/your-repo/factory-crawler
"""

import requests
import time
import re
import json
import sys
from datetime import datetime
from bs4 import BeautifulSoup

# DrissionPage - 强大的浏览器自动化库
from DrissionPage import ChromiumPage, ChromiumOptions

# 尝试加载配置
try:
    from config import KUAIDAILI_SECRET_ID, KUAIDAILI_SIGNATURE, CHROME_PATH
except ImportError:
    print("请先复制 config.template.py 为 config.py 并填入配置")
    sys.exit(1)

# 快代理API
PROXY_API = f"https://dps.kdlapi.com/api/getdps/?secret_id={KUAIDAILI_SECRET_ID}&signature={KUAIDAILI_SIGNATURE}&num=5&format=text&sep=1"


def get_proxy():
    """获取代理IP"""
    try:
        resp = requests.get(PROXY_API, timeout=10)
        proxies = [line.strip() for line in resp.text.strip().split('\n') if line.strip()]
        return proxies[0] if proxies else None
    except Exception as e:
        print(f"获取代理失败: {e}")
        return None


def crawl_factory(pages=1):
    """
    爬取厂房数据
    
    Args:
        pages: 爬取页数，默认1页
    
    Returns:
        list: 厂房信息列表
    """
    proxy = get_proxy()
    if not proxy:
        print("❌ 获取代理失败")
        return []
    
    print(f"🌐 使用代理: {proxy}")
    
    # 配置浏览器
    co = ChromiumOptions()
    co.set_browser_path(CHROME_PATH)
    co.set_argument('--no-sandbox')
    co.set_argument('--disable-dev-shm-usage')
    co.set_argument(f'--proxy-server=http://{proxy}')
    co.set_argument('--disable-blink-features=AutomationControlled')
    co.headless()  # 无头模式
    
    page = ChromiumPage(co)
    results = []
    
    try:
        for p in range(1, pages + 1):
            url = f"https://sh.58.com/changfang/pn{p}/" if p > 1 else "https://sh.58.com/changfang/"
            print(f"📖 访问: {url}")
            
            page.get(url)
            time.sleep(8)
            
            # 模拟滚动
            for _ in range(2):
                page.scroll.down(300)
                time.sleep(1)
            
            title = page.title
            print(f"📄 标题: {title}")
            
            if '验证码' in title:
                print("⚠️ 被验证码拦截，跳过此页")
                continue
            
            # 解析页面
            soup = BeautifulSoup(page.html, 'lxml')
            
            links = soup.find_all('a')
            for link in links:
                text = link.get_text(strip=True)
                href = link.get('href', '')
                
                # 筛选厂房相关
                if ('厂房' in text or '仓库' in text or '出租' in text) and 10 < len(text) < 100:
                    parent = link.find_parent(['div', 'li', 'td', 'tr'])
                    full_text = parent.get_text(' ', strip=True) if parent else text
                    
                    # 提取价格
                    price = ""
                    m = re.search(r'(\d+[\d,\.]*)\s*(元|万)', full_text[:200])
                    if m:
                        price = m.group(0)
                    
                    # 提取面积
                    area = ""
                    m = re.search(r'(\d+[\d,\.]*)\s*(㎡|平方米|平)', full_text)
                    if m:
                        area = m.group(0)
                    
                    # 处理URL
                    if href.startswith('//'):
                        url = 'https:' + href
                    elif href.startswith('/'):
                        url = 'https://sh.58.com' + href
                    else:
                        url = href
                    
                    results.append({
                        'title': text[:80],
                        'price': price or '面议',
                        'area': area,
                        'source': '58同城',
                        'url': url,
                        'crawl_time': datetime.now().isoformat()
                    })
            
            if p < pages:
                time.sleep(3)
        
        # 去重
        seen = set()
        unique = []
        for r in results:
            key = r['title'][:30]
            if key not in seen:
                seen.add(key)
                unique.append(r)
        
        return unique
        
    except Exception as e:
        print(f"❌ 爬取出错: {e}")
        return results
    finally:
        page.quit()


def generate_report(results):
    """
    生成日报
    
    Args:
        results: 厂房信息列表
    
    Returns:
        str: Markdown格式的日报
    """
    if not results:
        return "今日未获取到厂房信息"
    
    # 按价格排序
    def price_key(r):
        m = re.search(r'(\d+\.?\d*)', r['price'].replace(',', ''))
        return float(m.group(1)) if m else 999
    
    sorted_r = sorted(results, key=price_key)
    
    lines = [
        f"🏭 **厂房出租日报 | {datetime.now():%Y-%m-%d}**",
        f"\n共采集 **{len(sorted_r)}** 条厂房信息\n"
    ]
    
    for i, r in enumerate(sorted_r[:20], 1):
        lines.append(f"\n{i}. **{r['title'][:50]}**")
        info = f"   💰 {r['price']}"
        if r['area']:
            info += f" | 📐 {r['area']}"
        lines.append(info)
    
    return '\n'.join(lines)


def save_results(results, output_path=None):
    """
    保存结果到JSON文件
    
    Args:
        results: 厂房信息列表
        output_path: 输出路径，默认自动生成
    """
    if not results:
        return None
    
    output = output_path or f"factory_rental_{datetime.now():%Y%m%d_%H%M%S}.json"
    with open(output, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    return output


def main():
    """主函数"""
    print("=" * 50)
    print("🏗️  58同城厂房爬虫")
    print("=" * 50)
    
    # 爬取数据
    results = crawl_factory(pages=1)
    
    print(f"\n📊 获取 {len(results)} 条厂房信息")
    print("=" * 50)
    
    if results:
        # 保存
        output = save_results(results)
        print(f"💾 保存: {output}")
        
        # 生成报告
        print("\n" + generate_report(results))
    else:
        print("❌ 未获取到数据")


if __name__ == "__main__":
    main()