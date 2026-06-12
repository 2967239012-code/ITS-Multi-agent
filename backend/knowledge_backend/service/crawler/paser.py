from backend.knowledge_backend.utils.clean import Clean_Html


class HtmlParser:
    """负责解析html的格式转为markdown格式"""
    def parse_html_to_markdown(self,knowledge_no,html_data):
        #提取md需要的数据
        if not html_data or not html_data.get("content"):
            raise ValueError("数据不存在")

        itms=[f"# 知识库{knowledge_no}\n"]#知识库的项
        #1.提取标题
        title=html_data.get("title","暂无标题")
        itms.append(f"## {title}\n")

        #2.问题描述
        digest=html_data.get("digest")
        if digest:
            itms.append(f"## 问题描述\n{digest}\n")

        #3.构建知识库的分类系
        first_topic=html_data.get("firstTopicName")
        second_topic=html_data.get("secondTopicName")
        question_topic=html_data.get("questionCategoryName")
        category=[]
        if first_topic:
            category.append(f"主类别:{first_topic}\n")
        if second_topic:
            category.append(f"字类别:{second_topic}\n")
        if question_topic:
            category.append(f"问题类别:{question_topic}\n")
        if category:
            itms.append("## 分类\n"+"\n".join(category))

        #4.提取关键词（可以根据关键词召回，提高召回率）：打散，清洗，再组合
        keywords=html_data.get("keywords")
        keywords_list=[]
        if keywords:
            #按逗号切割关键词字符串，循环遍历每个关键词
            for keyword in keywords.split(","):
                # # 去首尾空格 + 删除所有内部空格，存入列表
                keywords_list.append(keyword.strip().replace(" ",""))
            #把列表用逗号拼接成一整个字符串
            keywords_str=",".join(keywords_list)
            itms.append(f"## 关键词\n{keywords_str}\n")

        #5.构建原信息（时效性和版本）
        original_info=[]
        creat_time=html_data.get("createTime")
        version=html_data.get("versionNo")
        if creat_time:
            original_info.append(f"创建时间:{creat_time}")
        if version:
            original_info.append(f"版本:{version}")
        if original_info:
            itms.append("## 元信息\n"+"|".join(original_info))

        #6.构建内容
        content=html_data.get("content")
        if content:
            #清洗和解析
            content=Clean_Html.clean_html(content)
            itms.append(f"## 解决方案\n{content}\n")

        #最下面用标题作为注释，提高检索
        itms.append(f"<!-- 文档主题：{title} (知识库编号：{knowledge_no})-->")

        return "\n".join(itms)




