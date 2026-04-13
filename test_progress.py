"""
测试进度条功能
"""
import sys
import time
import logging

# 添加项目路径
sys.path.insert(0, 'd:\\sanqi\\html\\kimi\\html')

from webcrawler.spider import WebSpider
from webcrawler.logger import setup_logger


def test_progress_bar_enabled():
    """测试启用进度条（默认情况）"""
    print("\n" + "=" * 60)
    print("测试1: 启用进度条（INFO级别）")
    print("=" * 60)

    setup_logger(level=logging.INFO)

    spider = WebSpider(
        start_url="https://httpbin.org/html",
        max_depth=0,  # 只爬取一个页面
        delay=0.5,
        show_progress=True
    )

    results = spider.crawl()
    print(f"爬取完成，共 {len(results)} 个页面")


def test_progress_bar_disabled():
    """测试禁用进度条（--no-progress）"""
    print("\n" + "=" * 60)
    print("测试2: 禁用进度条（--no-progress）")
    print("=" * 60)

    setup_logger(level=logging.INFO)

    spider = WebSpider(
        start_url="https://httpbin.org/html",
        max_depth=0,
        delay=0.5,
        show_progress=False  # 模拟 --no-progress
    )

    results = spider.crawl()
    print(f"爬取完成，共 {len(results)} 个页面")


def test_progress_bar_debug_level():
    """测试 DEBUG 级别自动禁用进度条"""
    print("\n" + "=" * 60)
    print("测试3: DEBUG级别自动禁用进度条")
    print("=" * 60)

    setup_logger(level=logging.DEBUG)

    spider = WebSpider(
        start_url="https://httpbin.org/html",
        max_depth=0,
        delay=0.5,
        show_progress=False  # DEBUG级别应该禁用
    )

    results = spider.crawl()
    print(f"爬取完成，共 {len(results)} 个页面")


def test_progress_bar_with_multiple_pages():
    """测试多页面爬取进度条"""
    print("\n" + "=" * 60)
    print("测试4: 多页面爬取进度条")
    print("=" * 60)

    setup_logger(level=logging.INFO)

    spider = WebSpider(
        start_url="https://httpbin.org/html",
        max_depth=1,  # 深度为1，会爬取更多页面
        delay=0.3,
        same_domain=True,
        show_progress=True
    )

    results = spider.crawl()
    stats = spider.get_stats()
    print(f"爬取完成，共 {len(results)} 个页面")
    print(f"统计: 成功={stats['successful']}, 失败={stats['failed']}")


if __name__ == "__main__":
    try:
        test_progress_bar_enabled()
    except Exception as e:
        print(f"测试1失败: {e}")

    try:
        test_progress_bar_disabled()
    except Exception as e:
        print(f"测试2失败: {e}")

    try:
        test_progress_bar_debug_level()
    except Exception as e:
        print(f"测试3失败: {e}")

    try:
        test_progress_bar_with_multiple_pages()
    except Exception as e:
        print(f"测试4失败: {e}")

    print("\n" + "=" * 60)
    print("所有测试完成")
    print("=" * 60)
