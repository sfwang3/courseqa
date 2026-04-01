import json
import os


def read_markdown_file(file_path):
    """读取 Markdown 文件内容。"""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        print(f"错误：找不到文件 {file_path}")
        return None
    except Exception as e:
        print(f"读取文件时发生错误：{e}")
        return None


def split_paragraphs(text):
    """按空行切分段落，并过滤空段落。"""
    paragraphs = text.split("\n\n")
    cleaned_paragraphs = []
    for p in paragraphs:
        p = p.strip()
        if p:
            cleaned_paragraphs.append(p)
    return cleaned_paragraphs


def check_empty_or_blank_text(content):
    """校验文件内容是否为空"""
    return len(content.strip()) == 0


def get_paragraph_stats(paragraphs):
    """统计段落信息。"""
    num_paragraphs = len(paragraphs)
    longest_length = max((len(p) for p in paragraphs), default=0)
    return num_paragraphs, longest_length


def get_total_characters(text):
    """计算文本总字符数"""
    return len(text)


def get_average_length(paragraphs):
    """计算平均段落长度"""
    if len(paragraphs) == 0:
        return 0.0
    total = sum(len(p) for p in paragraphs)
    return round(total / len(paragraphs), 2)


def write_formatted_paragraphs(paragraphs, output_path):
    """按照规范格式写入段落"""
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as file:
            for i, paragraph in enumerate(paragraphs, 1):
                para_length = len(paragraph)
                file.write(f"段落 {i}\n长度：{para_length}\n内容：\n{paragraph}\n{'-' * 40}\n")
        return True
    except Exception as e:
        print(f"写入文件时发生错误：{e}")
        return False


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


def build_chunks(doc_name, paragraphs):
    """
    将段落列表转换为 chunk 列表。
    """
    chunks = []
    for pid, paragraph in enumerate(paragraphs, 1):
        chunk = {
            "doc": doc_name,
            "pid": pid,
            "text": paragraph
        }
        chunks.append(chunk)
    return chunks


def dumps_chunk(chunk):
    """
    将 Python 字典转换为 JSON 字符串。
    """
    return json.dumps(chunk, ensure_ascii=False, sort_keys=True)


def loads_chunk(json_text):
    """
    将 JSON 字符串恢复为 Python 字典。
    """
    return json.loads(json_text)


def write_chunks_jsonl(chunks, output_path):
    """
    将全局所有 chunk 列表写入 JSONL 文件。
    """
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as file:
            for chunk in chunks:
                json_line = dumps_chunk(chunk)
                file.write(json_line + "\n")
        return True
    except Exception as e:
        print(f"写入 JSONL 文件时发生错误：{e}")
        return False


# === 修改处：top_k 改回 5 ===
def search_count(query, chunks, top_k=5):
    """
    用最简单的“出现次数”方法进行检索（大小写不敏感）。
    """
    query = query.strip()
    if not query:
        return []
    if top_k <= 0:
        top_k = 5

    query_lower = query.lower()
    results = []
    for chunk in chunks:
        text = chunk["text"]
        score = text.lower().count(query_lower)

        if score > 0:
            result = {
                "score": score,
                "doc": chunk["doc"],
                "pid": chunk["pid"],
                "text": chunk["text"]
            }
            results.append(result)

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]


# 【升级任务二修改】：增加 max_length 参数，默认设为 150
def print_search_results(query, results, max_length=150):
    """
    以一致、友好的格式打印检索结果，并对长文本进行截断展示。
    """
    print("\n" + "=" * 60)
    print(f"查询词：{query}")
    print("=" * 60)

    if not results:
        print("没有找到相关结果。")
        return

    for i, item in enumerate(results, 1):
        print(f"[Top {i}] 分数：{item['score']} | 来源：{item['doc']} 第 {item['pid']} 段")

        text = item["text"]
        if len(text) > max_length:
            print(f"（提示：正文过长，此处仅展示前 {max_length} 个字符）")
            print(text[:max_length] + "......")
        else:
            print(text)

        print("-" * 60)


def get_user_input(prompt_text, default_path):
    user_input = input(f"{prompt_text} (默认: {default_path}): ").strip()
    return user_input if user_input else default_path


def find_all_md_files(folder_path):
    md_files = []
    for filename in os.listdir(folder_path):
        if filename.lower().endswith('.md'):
            full_path = os.path.join(folder_path, filename)
            if os.path.isfile(full_path):
                md_files.append(full_path)
    return md_files


def process_single_md_file(file_path, output_root_dir):
    file_name = os.path.splitext(os.path.basename(file_path))[0]
    output_paras_path = os.path.join(output_root_dir, f"{file_name}_paras.txt")
    output_report_path = os.path.join(output_root_dir, f"{file_name}_report.txt")
    doc_name = os.path.basename(file_path)

    print(f"\n{'=' * 50}")
    print(f"开始处理文件：{file_path}")

    content = read_markdown_file(file_path)
    if content is None:
        return []

    if check_empty_or_blank_text(content):
        print("异常处理：文件存在，但内容为空或全是空白字符，无有效文本！")
        return []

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
        return []

    if write_formatted_paragraphs(paragraphs, output_paras_path):
        print(f"段落已成功写入：{output_paras_path}")

    if write_report_file(file_path, total_chars, num_paragraphs, longest_length, avg_length, output_report_path):
        print(f"统计报告已成功写入：{output_report_path}")

    return build_chunks(doc_name, paragraphs)


def main():
    DEFAULT_FOLDER_PATH = r'D:\cxdownload\人机交互软件设计\实践\实践五\05 实践五要求\courseqa\data\md'
    DEFAULT_OUTPUT_ROOT = r'D:\cxdownload\人机交互软件设计\实践\实践五\05 实践五要求\courseqa\output'
    JSONL_OUTPUT_PATH = os.path.join(DEFAULT_OUTPUT_ROOT, 'chunks.jsonl')

    folder_path = get_user_input("请输入 MD 文件所在文件夹路径", DEFAULT_FOLDER_PATH)

    if not os.path.isdir(folder_path):
        print(f"异常提示：文件夹不存在 -> {folder_path}")
        return

    md_files = find_all_md_files(folder_path)
    if not md_files:
        print("异常提示：文件夹中未找到任何 .md 文件！")
        return

    print(f"共找到 {len(md_files)} 个 MD 文件，开始批量处理...")

    all_chunks = []
    for file in md_files:
        file_chunks = process_single_md_file(file, DEFAULT_OUTPUT_ROOT)
        all_chunks.extend(file_chunks)

    print(f"\n{'=' * 50}")
    print("批量处理完成！开始生成全局检索引擎数据...")

    if write_chunks_jsonl(all_chunks, JSONL_OUTPUT_PATH):
        print(f"已生成 JSONL 文件：{JSONL_OUTPUT_PATH}")
    else:
        print("JSONL 文件生成失败。")

    while True:
        query = input("\n请输入查询词（输入 'exit' 退出）：").strip()
        if query.lower() in ['q', 'exit']:
            break

        # 过滤掉空查询
        if not query:
            print("查询词不能为空，请重新输入。")
            continue

        results = search_count(query, all_chunks, top_k=5)
        print_search_results(query, results)


if __name__ == '__main__':
    main()