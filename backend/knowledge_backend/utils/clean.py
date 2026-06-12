import re

from bs4 import BeautifulSoup, Tag
from markdownify import markdownify


class Clean_Html:
    """
    用于清理html数据
    """
    @staticmethod
    def clean_html(html_data):
        if not html_data:
            raise ValueError("数据不存在")
        soup=BeautifulSoup(html_data,"html.parser")
        #移除标签
        for tag in soup.find_all(["script","style","noscript"]):
            tag.decompose()
        #移除广告
        for ad in soup.select(".mceNonEditable"):
            ad.decompose()

        #查找所有加粗标签,把两个加粗标签内容合并
        targs=soup.find_all(["strong","b"])
        for targ in targs:
            if not targ.parent:
                continue
            #获取下一个兄弟节点
            next_node=targ.next_sibling
            """
            判断条件：1.下一个兄弟节点存在
                    2.下一个兄弟也是tag对象
                    3.下一个兄弟的标签名相同
            """
            if next_node and isinstance(next_node,Tag) and next_node.name==targ.name:
                #把下一个标签的内容合并到当前标签中
                targ.extend(next_node.contents)
                next_node.decompose()
        result = str(soup)
        markdown = markdownify(result)
        markdown = re.sub(r'<[^>]+>', '', markdown)
        return markdown

    @staticmethod
    def cleanFileName(fileName):
        """
        清理文件名
        """
        if not fileName:
            raise ValueError("文件名不存在")
        a=r'[\/:*?"<>|]'
        return re.sub(a,"-",fileName)



