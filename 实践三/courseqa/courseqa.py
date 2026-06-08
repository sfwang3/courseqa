import os


def read_md_file(file_path):
    """
    读取 Markdown 文件内容。

    参数:
        file_path (str): Markdown 文件路径

    返回:
        str 或 None: 成功时返回文件内容，失败时返回 None
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        return content
    except FileNotFoundError:
        print(f"错误：找不到文件 {file_path}")
        return None
    except Exception as e:
        print(f"读取文件时发生错误：{e}")
        return None


def split_paragraphs(text):
    """
    按空行拆分文本为段落列表，并过滤空段落。

    参数:
        text (str): 输入文本

    返回:
        list[str]: 段落列表
    """
    raw_paragraphs = text.split("\n\n")
    paragraphs = [p.strip() for p in raw_paragraphs if p.strip()]
    return paragraphs


def get_paragraph_stats(paragraphs):
    """
    统计段落信息。

    参数:
        paragraphs (list[str]): 段落列表

    返回:
        tuple[int, int]: (段落数, 最长段落长度)
    """
    num_paragraphs = len(paragraphs)
    longest_length = max((len(p) for p in paragraphs), default=0)
    return num_paragraphs, longest_length


def write_paragraphs_to_file(paragraphs, output_path):
    """
    将段落写入文件，每段前加编号。

    参数:
        paragraphs (list[str]): 段落列表
        output_path (str): 输出文件路径

    返回:
        bool: 写入成功返回 True，否则返回 False
    """
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as file:
            for i, paragraph in enumerate(paragraphs, 1):
                file.write(f"段落 {i}:\n")
                file.write(paragraph)
                file.write("\n")
                file.write("-" * 40)
                file.write("\n")
        return True
    except Exception as e:
        print(f"写入文件时发生错误：{e}")
        return False


def get_total_characters(text):
    """新增函数：计算文本总字符数"""
    return len(text)

def get_average_length(paragraphs):
    """新增函数：计算平均段落长度"""
    if len(paragraphs) == 0:
        return 0.0
    total = sum(len(p) for p in paragraphs)
    return round(total / len(paragraphs), 2)

def write_report_file(file_path, total_chars, num_paragraphs, longest_length, avg_length, report_path):
    """生成统计报告文件 report.txt"""
    try:
        output_dir = os.path.dirname(report_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("===== Markdown 文件统计报告 =====\n")
            f.write(f"原文件路径：{file_path}\n")
            f.write(f"文本总字符数：{total_chars} 个\n")
            f.write(f"总段落数：{num_paragraphs} 段\n")
            f.write(f"最长段落长度：{longest_length} 个字符\n")
            f.write(f"平均段落长度：{avg_length} 个字符\n")
        return True
    except Exception as e:
        print(f"写入报告文件错误：{e}")
        return False


def get_user_input(prompt_text, default_path):
    """
    获取用户输入，回车则使用默认路径
    :param prompt_text: 提示文字
    :param default_path: 默认路径
    :return: 最终使用的路径
    """
    user_input = input(f"{prompt_text} (默认: {default_path}): ").strip()
    # 使用默认路径
    return user_input if user_input else default_path

def check_file_exists(file_path):
    """
    验证文件是否存在，处理路径异常
    """
    if not os.path.exists(file_path):
        print(f"异常提示：文件路径不存在 -> {file_path}")
        return False
    if not file_path.endswith('.md'):
        print(f" 警告：输入的文件不是 Markdown 文件！")
    return True

def check_empty_or_blank_text(content):
    """
    校验文件内容
    覆盖：文件存在但内容为空 | 全是空格/空行/制表符
    """
    # 去除所有空白字符后判断是否为空
    return len(content.strip()) == 0

def write_formatted_paragraphs(paragraphs, output_path):
    """
    按照规范格式写入段落（包含段落编号、长度、内容）
    """
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as file:
            for i, paragraph in enumerate(paragraphs, 1):
                para_length = len(paragraph)
                file.write(f"段落 {i}\n")
                file.write(f"长度：{para_length}\n")
                file.write(f"内容：\n")
                file.write(paragraph)
                file.write("\n")
                file.write("-" * 40)
                file.write("\n")
        return True
    except Exception as e:
        print(f"写入文件时发生错误：{e}")
        return False

# 函数：遍历文件夹，获取所有.md文件
def find_all_md_files(folder_path):
    """
    遍历指定文件夹，返回所有 .md 格式文件的完整路径
    """
    md_files = []
    # 遍历文件夹
    for filename in os.listdir(folder_path):
        # 筛选.md文件
        if filename.lower().endswith('.md'):
            full_path = os.path.join(folder_path, filename)
            # 只添加文件，排除文件夹
            if os.path.isfile(full_path):
                md_files.append(full_path)
    return md_files

# 函数：封装单个文件处理逻辑
def process_single_md_file(file_path, output_root_dir):
    """
    处理单个 MD 文件：读取、拆分、统计、输出
    为每个文件生成独立的结果文件
    """
    # 生成独立输出文件名（原文件名+_paras.txt）
    file_name = os.path.splitext(os.path.basename(file_path))[0]
    output_path = os.path.join(output_root_dir, f"{file_name}_paras.txt")
    report_path = os.path.join(output_root_dir, f"{file_name}_report.txt")

    print(f"\n{'='*50}")
    print(f"开始处理文件：{file_path}")

    content = read_md_file(file_path)
    if content is None:
        return

    if check_empty_or_blank_text(content):
        print("异常处理：文件存在，但内容为空或全是空白字符，无有效文本！")
        return

    paragraphs = split_paragraphs(content)
    num_paragraphs, longest_length = get_paragraph_stats(paragraphs)
    total_chars = get_total_characters(content)
    avg_length = get_average_length(paragraphs)

    print(f"段落数：{num_paragraphs}")
    print(f"最长段落长度：{longest_length} 个字符")
    print(f"总字符数：{total_chars} 个")
    print(f"平均段落长度：{avg_length} 个字符")

    if num_paragraphs == 0:
        print("没有找到有效段落，未生成输出文件。")
        return

    # 规范格式写入
    success = write_formatted_paragraphs(paragraphs, output_path)
    if success:
        print(f"段落已成功写入：{output_path}")
    else:
        print("段落写入失败。")

    # 写入报告
    report_success = write_report_file(file_path, total_chars, num_paragraphs, longest_length, avg_length, report_path)
    if report_success:
        print(f"统计报告已成功写入：{report_path}")
    else:
        print("报告文件写入失败。")



def main():
    """
    批量处理 MD 文件
    """
    # 默认文件夹路径（data/md/）
    DEFAULT_FOLDER_PATH = 'D:/cxdownload/人机交互软件设计/实践三/data/md'
    DEFAULT_OUTPUT_ROOT = 'D:/cxdownload/人机交互软件设计/实践三/output'

    # 获取用户输入的文件夹路径
    folder_path = get_user_input("请输入 MD 文件所在文件夹路径", DEFAULT_FOLDER_PATH)
    
    # 校验文件夹是否存在
    if not os.path.isdir(folder_path):
        print(f"异常提示：文件夹不存在 -> {folder_path}")
        return

    # 获取所有 MD 文件
    md_files = find_all_md_files(folder_path)
    if not md_files:
        print("异常提示：文件夹中未找到任何 .md 文件！")
        return

    print(f"共找到 {len(md_files)} 个 MD 文件，开始批量处理...")

    # 批量处理所有文件
    for file in md_files:
        process_single_md_file(file, DEFAULT_OUTPUT_ROOT)

    print(f"\n{'='*50}")
    print("批量处理完成！")

if __name__ == '__main__':
    main()