import logging
from pathlib import Path


def load_agent_propmt(name):
    """加载提示词"""
    try:
        current_dir=Path(__file__).parent
        prompmt_dir=current_dir.parent / "propmt"
        path=prompmt_dir / f"{name}.md"
        with open(path,"r",encoding="utf-8") as f:
            prompt=f.read().strip()
            logging.debug(f"加载提示词成功:{name}")
            return prompt
    except Exception as e:
        logging.error(f"加载提示词失败:{name}")
        raise e