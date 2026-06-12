import os
class file_settings:
    @staticmethod
    def save_file(md_file_path,md_file_content):
        if not md_file_content:
            print("数据不存在,跳过")
            return
        directory=os.path.dirname(md_file_path)#提取文件所在文件夹路径（data/crawl），检查完整父目录路径。
        if directory:
            os.makedirs(directory,exist_ok=True)#创建目标文件夹，exist_ok=True避免文件夹已存在时报错
            with open(md_file_path,"w",encoding="utf-8") as f:
                f.write(md_file_content)
