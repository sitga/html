"""
进度条管理模块

使用 tqdm 实现进度条功能，支持：
- 仅在非 DEBUG 日志级别显示
- 显示爬取进度、速度、剩余时间
- 不干扰日志输出
- 兼容 Windows/Linux 终端
"""
import logging
import sys
from typing import Optional

from tqdm import tqdm


class ProgressBar:
    """
    进度条管理类
    
    封装 tqdm 进度条，提供爬虫专用的进度显示功能
    """
    
    def __init__(
        self,
        total: int = 0,
        disable: bool = False,
        log_level: int = logging.INFO
    ):
        """
        初始化进度条
        
        Args:
            total: 总任务数
            disable: 是否禁用进度条
            log_level: 当前日志级别
        """
        self.total = total
        self.disable = disable
        self.log_level = log_level
        
        self._pbar: Optional[tqdm] = None
        self._is_debug = log_level == logging.DEBUG
        
        if self._should_show_progress():
            self._create_pbar()
    
    def _should_show_progress(self) -> bool:
        """判断是否应该显示进度条"""
        if self.disable:
            return False
        if self._is_debug:
            return False
        if not self._is_terminal():
            return False
        return True
    
    @staticmethod
    def _is_terminal() -> bool:
        """检查是否在终端环境中运行"""
        try:
            return sys.stdout.isatty() and sys.stderr.isatty()
        except Exception:
            return False
    
    def _create_pbar(self):
        """创建 tqdm 进度条实例"""
        self._pbar = tqdm(
            total=self.total if self.total > 0 else None,
            desc="爬取进度",
            unit="页",
            unit_scale=False,
            dynamic_ncols=True,
            bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]',
            file=sys.stderr,
            mininterval=0.5,
            smoothing=0.3
        )
    
    def update(self, n: int = 1, desc: Optional[str] = None):
        """
        更新进度条
        
        Args:
            n: 增加的进度数
            desc: 更新描述文字
        """
        if self._pbar is not None:
            if desc:
                self._pbar.set_description(desc)
            self._pbar.update(n)
    
    def set_total(self, total: int):
        """
        设置总任务数
        
        Args:
            total: 总任务数
        """
        self.total = total
        if self._pbar is not None:
            self._pbar.total = total
    
    def inc_total(self, n: int = 1):
        """
        增加总任务数
        
        Args:
            n: 增加的任务数
        """
        self.total += n
        if self._pbar is not None:
            self._pbar.total = self.total
    
    def close(self):
        """关闭进度条"""
        if self._pbar is not None:
            self._pbar.close()
            self._pbar = None
    
    def write(self, message: str):
        """
        输出消息（不干扰进度条）
        
        Args:
            message: 要输出的消息
        """
        if self._pbar is not None:
            self._pbar.write(message, file=sys.stderr)
        else:
            print(message, file=sys.stderr)
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()
        return False
    
    @property
    def n(self) -> int:
        """当前进度"""
        return self._pbar.n if self._pbar else 0
    
    @property
    def is_enabled(self) -> bool:
        """进度条是否启用"""
        return self._pbar is not None


class CrawlProgressTracker:
    """
    爬虫进度跟踪器
    
    跟踪爬取进度并提供统计信息
    """
    
    def __init__(self, progress_bar: Optional[ProgressBar] = None):
        """
        初始化进度跟踪器
        
        Args:
            progress_bar: 进度条实例
        """
        self.progress_bar = progress_bar
        self.crawled_count = 0
        self.success_count = 0
        self.fail_count = 0
        self.total_discovered = 0
    
    def on_url_discovered(self, count: int = 1):
        """
        当发现新 URL 时调用
        
        Args:
            count: 发现的 URL 数量
        """
        self.total_discovered += count
        if self.progress_bar:
            self.progress_bar.inc_total(count)
    
    def on_crawl_start(self, url: str):
        """
        当开始爬取 URL 时调用
        
        Args:
            url: 正在爬取的 URL
        """
        pass
    
    def on_crawl_success(self, url: str, title: str = ""):
        """
        当爬取成功时调用
        
        Args:
            url: 爬取的 URL
            title: 页面标题
        """
        self.crawled_count += 1
        self.success_count += 1
        if self.progress_bar:
            short_title = title[:30] + "..." if len(title) > 30 else title
            self.progress_bar.update(1, desc=f"爬取: {short_title}")
    
    def on_crawl_fail(self, url: str, error: str = ""):
        """
        当爬取失败时调用
        
        Args:
            url: 爬取失败的 URL
            error: 错误信息
        """
        self.crawled_count += 1
        self.fail_count += 1
        if self.progress_bar:
            self.progress_bar.update(1, desc=f"失败: {url[:40]}")
    
    def get_stats(self) -> dict:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        return {
            'crawled': self.crawled_count,
            'success': self.success_count,
            'failed': self.fail_count,
            'total_discovered': self.total_discovered
        }
    
    def close(self):
        """关闭进度跟踪器"""
        if self.progress_bar:
            self.progress_bar.close()
