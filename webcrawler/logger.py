"""
日志配置模块
"""
import logging
import sys
from datetime import datetime


class TqdmLoggingHandler(logging.StreamHandler):
    """
    兼容 tqdm 进度条的日志处理器
    
    使用 tqdm.write() 输出日志，避免干扰进度条显示
    """
    
    def __init__(self, stream=None, use_tqdm: bool = True):
        """
        初始化处理器
        
        Args:
            stream: 输出流
            use_tqdm: 是否使用 tqdm 输出
        """
        super().__init__(stream)
        self.use_tqdm = use_tqdm
    
    def emit(self, record):
        """
        输出日志记录
        
        Args:
            record: 日志记录
        """
        try:
            msg = self.format(record)
            if self.use_tqdm:
                try:
                    from tqdm import tqdm
                    tqdm.write(msg, file=self.stream)
                except ImportError:
                    self.stream.write(msg + self.terminator)
            else:
                self.stream.write(msg + self.terminator)
            self.flush()
        except Exception:
            self.handleError(record)


def setup_logger(
    name: str = "webcrawler",
    level: int = logging.INFO,
    log_file: str = None,
    use_tqdm: bool = True
) -> logging.Logger:
    """
    配置并返回日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        log_file: 日志文件路径，如果为None则只输出到控制台
        use_tqdm: 是否使用 tqdm 兼容的日志输出
    
    Returns:
        logging.Logger: 配置好的日志记录器
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    logger.handlers.clear()
    
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_handler = TqdmLoggingHandler(sys.stdout, use_tqdm=use_tqdm)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str = "webcrawler") -> logging.Logger:
    """
    获取日志记录器
    
    Args:
        name: 日志记录器名称
    
    Returns:
        logging.Logger: 日志记录器
    """
    return logging.getLogger(name)
