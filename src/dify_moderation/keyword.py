from pathlib import Path
from typing import Optional

from flashtext import KeywordProcessor


class KeywordManager:
    """敏感词管理器"""

    def __init__(self, keywords_dir: Path, logger: Optional[logging.Logger] = None):
        self.keywords_dir = keywords_dir
        self.logger = logger
        self.processors: dict[str, KeywordProcessor] = {}
        self._load_keywords()

    def _load_keywords(self) -> None:
        """加载所有分类的敏感词库"""
        self.processors = {}
        if not self.keywords_dir.exists():
            if self.logger:
                self.logger.warning(f"关键词目录不存在: {self.keywords_dir}")
            return

        for file_path in self.keywords_dir.glob("*.txt"):
            category = file_path.stem  # 使用文件名作为类别名
            processor = KeywordProcessor(case_sensitive=False)

            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    word = line.strip()
                    # 跳过空行和注释行
                    if word and not word.startswith("#"):
                        processor.add_keyword(word)

            self.processors[category] = processor
            if self.logger:
                self.logger.info(f"已加载 {category} 类别，共 {len(processor)} 个关键词")

    def check(self, text: str) -> tuple[list[str], dict[str, list[str]]]:
        """
        检测文本中的敏感词

        Returns:
            all_keywords: 所有检测到的敏感词
            categories: 按类别分组的敏感词
        """
        if not self.processors:
            return [], {}

        text = text or ""
        all_keywords: list[str] = []
        categories: dict[str, list[str]] = {}

        for category, processor in self.processors.items():
            found = processor.extract_keywords(text)
            if found:
                unique_found = list(set(found))  # 去重
                all_keywords.extend(unique_found)
                categories[category] = unique_found

        # 去重
        if all_keywords:
            all_keywords = list(set(all_keywords))

        return all_keywords, categories

    def reload(self) -> None:
        """重新加载敏感词库（用于热更新）"""
        self._load_keywords()

    def count(self) -> int:
        """返回已加载的关键词处理器数量"""
        return len(self.processors)
