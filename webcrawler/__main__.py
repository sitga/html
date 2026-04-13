"""
Web Crawler - 主入口模块

支持通过命令行运行: python -m webcrawler <URL> [选项]
"""
import sys
import logging

from .cli import parse_args, validate_args, print_config
from .logger import setup_logger
from .spider import WebSpider
from .exporter import DataExporter
from .progress import ProgressBar, CrawlProgressTracker


def main():
    """主函数"""
    args = parse_args()
    
    if not validate_args(args):
        sys.exit(1)
    
    print_config(args)
    
    log_level = getattr(logging, args.log_level.upper())
    use_tqdm = not args.no_progress and log_level != logging.DEBUG
    setup_logger(level=log_level, log_file=args.log_file, use_tqdm=use_tqdm)
    
    show_progress = not args.no_progress and log_level != logging.DEBUG
    
    progress_bar = None
    tracker = None
    
    try:
        headers = {}
        if args.user_agent:
            headers['User-Agent'] = args.user_agent
        
        if show_progress:
            progress_bar = ProgressBar(total=1, disable=False, log_level=log_level)
            tracker = CrawlProgressTracker(progress_bar)
            
            spider = WebSpider(
                start_url=args.url,
                max_depth=args.depth,
                delay=args.delay,
                same_domain=args.same_domain,
                headers=headers if headers else None,
                timeout=args.timeout,
                max_retries=args.retries,
                on_success=tracker.on_crawl_success,
                on_fail=tracker.on_crawl_fail,
                on_discover=tracker.on_url_discovered
            )
        else:
            spider = WebSpider(
                start_url=args.url,
                max_depth=args.depth,
                delay=args.delay,
                same_domain=args.same_domain,
                headers=headers if headers else None,
                timeout=args.timeout,
                max_retries=args.retries
            )
        
        results = spider.crawl()
        
        if tracker:
            tracker.close()
        
        stats = spider.get_stats()
        
        print("\n" + "=" * 60)
        print("爬取统计")
        print("=" * 60)
        print(f"总页面数:    {stats['total_pages']}")
        print(f"成功:        {stats['successful']}")
        print(f"失败:        {stats['failed']}")
        print(f"发现链接数:  {stats['total_links_found']}")
        print(f"唯一URL数:   {stats['unique_urls_crawled']}")
        print("=" * 60 + "\n")
        
        if results:
            exporter = DataExporter(output_dir=args.output)
            
            if args.format in ('json', 'both'):
                json_file = exporter.export_json(results)
                print(f"✓ JSON导出: {json_file}")
            
            if args.format in ('csv', 'both'):
                csv_file = exporter.export_csv(results)
                print(f"✓ CSV导出:  {csv_file}")
            
            stats_file = exporter.export_stats(stats)
            print(f"✓ 统计导出: {stats_file}")
            
            print(f"\n所有文件已保存到: {args.output}/")
        else:
            print("警告: 没有爬取到任何数据")
        
        print("\n爬取完成！")
        
    except KeyboardInterrupt:
        print("\n\n用户中断，正在退出...")
        if tracker:
            tracker.close()
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {str(e)}", file=sys.stderr)
        if tracker:
            tracker.close()
        sys.exit(1)


if __name__ == '__main__':
    main()
