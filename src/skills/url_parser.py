import requests
from bs4 import BeautifulSoup
import re
from typing import Dict, Any, Optional


class URLParser:
    """精简的腾讯文档URL解析器"""

    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def parse_url(self, url: str) -> Dict[str, Any]:
        """解析腾讯文档URL并提取内容"""
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # 提取标题
            title = self._extract_title(soup)

            # 提取文档内容
            content = self._extract_content(soup)

            # 清理内容，过滤界面元素
            clean_content = self._clean_content(content)

            return {
                'success': True,
                'title': title,
                'content': clean_content,
                'word_count': len(clean_content.split()) if clean_content else 0
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'content': ''
            }

    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取文档标题"""
        # 尝试多种方式获取标题
        title_selectors = [
            'title',
            'h1',
            '.doc-title',
            '[data-title]'
        ]

        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                text = element.get_text().strip()
                if text and '腾讯文档' not in text:
                    return text

        return '未知标题'

    def _extract_content(self, soup: BeautifulSoup) -> str:
        """提取文档正文内容，保持原始顺序"""
        # 先移除不需要的元素，但保持DOM结构
        for tag in soup(['script', 'style']):
            tag.decompose()

        # 移除明显的导航和工具栏元素
        for element in soup.select('.toolbar, .menu-bar, .status-bar, nav, header, footer'):
            element.decompose()

        # 尝试找到主要内容区域，按优先级排序
        content_selectors = [
            '.doc-content',
            '.document-content',
            '.editor-content',
            '.content-area',
            '[role="main"]',
            'main',
            'article',
            '.content',
            'body'
        ]

        content_element = None
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                break

        if not content_element:
            content_element = soup

        # 使用更细致的文本提取，保持顺序
        text = self._extract_text_preserve_order(content_element)

        return text.strip()

    def _extract_text_preserve_order(self, element) -> str:
        """提取文本内容，保持原始顺序"""
        # 获取所有文本节点，保持DOM顺序
        texts = []

        # 遍历所有文本节点
        for string in element.stripped_strings:
            text = string.strip()
            if text:
                texts.append(text)

        # 用换行符连接，保持基本结构
        return '\n'.join(texts)

    def _clean_content(self, content: str) -> str:
        """清理内容，过滤掉界面元素但保持顺序"""
        if not content:
            return ''

        # 需要过滤的界面元素关键词（精确匹配）
        filter_patterns = [
            r'^个人$',
            r'^只能查看$',
            r'^登录腾讯文档$',
            r'^菜单$',
            r'^插入$',
            r'^正文$',
            r'^默认字体$',
            r'^四号$',
            r'^快捷工具$',
            r'^PDF转换$',
            r'^生成图片$',
            r'^打印$',
            r'^__WEBLAYOUT_STATUSBAR_ICON_PLACEHOLDER__$',
            r'^\d+%$',
            r'^[1-9]\.$',
            r'^[a-zA-Z]\.$',
            r'^●$'
        ]

        lines = content.split('\n')
        clean_lines = []
        skip_next_empty = False

        for i, line in enumerate(lines):
            line = line.strip()

            # 跳过空行
            if not line:
                if not skip_next_empty:
                    # 保留一些空行以维持文档结构
                    if i > 0 and clean_lines and clean_lines[-1] != '':
                        clean_lines.append('')
                continue

            skip_next_empty = False

            # 检查是否匹配过滤模式
            should_filter = False
            for pattern in filter_patterns:
                if re.match(pattern, line, re.IGNORECASE):
                    should_filter = True
                    skip_next_empty = True  # 过滤后跳过下一个空行
                    break

            if not should_filter:
                clean_lines.append(line)

        # 重新组合内容
        result = '\n'.join(clean_lines)

        # 清理多余的空行，但保持段落结构
        result = re.sub(r'\n\s*\n\s*\n', '\n\n', result)  # 最多保留双空行
        result = re.sub(r' +', ' ', result)  # 合并多个空格

        return result.strip()


def extract_document_text(url: str) -> str:
    """便捷函数：提取腾讯文档文本内容"""
    parser = URLParser()
    result = parser.parse_url(url)

    if result['success']:
        return result['content']
    else:
        return f"解析失败: {result['error']}"


def parse_document_url(url: str) -> Dict[str, Any]:
    """便捷函数：解析腾讯文档URL"""
    parser = URLParser()
    return parser.parse_url(url)


# 使用示例
if __name__ == "__main__":
    # 测试URL
    test_url = "https://docs.qq.com/doc/DTVNwVFJSTXZZdmdV"

    print("腾讯文档内容提取测试")
    print("=" * 50)

    # 使用类方法
    parser = URLParser()
    result = parser.parse_url(test_url)

    if result['success']:
        print(f"标题: {result['title']}")
        print(f"字数: {result['word_count']}")
        print(f"内容:\n{result['content']}")
    else:
        print(f"解析失败: {result['error']}")

    print("\n" + "=" * 50)

    # 使用便捷函数
    text = extract_document_text(test_url)
    print("使用便捷函数提取的内容:")
    print(text)
