import os
import re


class Markdown:
    """
    用于处理markdown数据
    """
    @staticmethod
    async def get_mddata(path: str):
        #获取指定路径下的数据
        md = []
        if not os.path.exists(path):
            return md
        #正则：(数字)-文件名.md，仅捕获数字group1
        filename_pattern = re.compile(r"^(\d+)-(.*)\.md$")
        for file in os.listdir(path):
            if file.endswith(".md"):
                mat = filename_pattern.match(file)
                if mat:
                    # 编号=group1，标题=group2
                    title = mat.group(2).strip()
                else:
                    # 不符合 数字-标题.md 格式，去掉后缀当标题
                    title = os.path.splitext(file)[0].strip()
                md.append(
                    {
                        "path": os.path.join(path, file),
                        "title": title
                    }
                )
        return md

    @staticmethod
    async def get_title(path: str):
        """
        获取markdown的标题
        :param path: markdown文件路径
        :return: 标题
        """
        if not os.path.exists(path):
            return ""
        filename=os.path.basename(path)
        filename_pattern = re.compile(r"^(\d+)-(.*)\.md$")
        mat = filename_pattern.match(filename)
        if mat:
            # 编号=group1，标题=group2
            title = mat.group(2).strip()
        else:
            # 不符合 数字-标题.md 格式，去掉后缀当标题
            title = os.path.splitext(filename)[0].strip()
        return title