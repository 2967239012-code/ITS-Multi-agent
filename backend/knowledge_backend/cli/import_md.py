import os
import time

from backend.knowledge_backend.service.crawler.crawl_knowledge_base import KnowledgeClient
from backend.knowledge_backend.service.crawler.paser import HtmlParser
from backend.knowledge_backend.utils.clean import Clean_Html
from backend.knowledge_backend.utils.setting import settings
from backend.knowledge_backend.file_related.File import file_settings


def main():
    success=0
    default=0
    for i in range(1,10):
        content=KnowledgeClient.get_knowledge_base(i)
        if content and content.get("content"):
            parser=HtmlParser()
            md=parser.parse_html_to_markdown(i,content)
            #获取文件名
            md_name=content.get("title","无标题")
            #清洗文件名
            clean_title=Clean_Html.cleanFileName(md_name)
            #限制文件名长度,删除字符串最右侧所有连续的下划线_，左边和中间下划线不动
            if len(clean_title)>50:
                clean_title=clean_title[:50].rstrip("_")
            #构建md文件名
            md_file_name=f"{i:02d}-{clean_title}.md"
            #构建文件路径,join是把路径和文件名拼接成完整的路径
            md_file_path=os.path.join(settings.CRAWL_OUTPUT_DIR,md_file_name)
            #保存文件到指定目录
            file_settings.save_file(md_file_path,md)
            success+=1
            print(f"成功保存文件：{md_file_name}")
        else:
            default+=1
            print(f"获取知识库编号：{i} 失败")
        time.sleep(0.2)
    print(f"成功保存文件：{success}个，失败：{default}个")

if __name__ == '__main__':
    main()