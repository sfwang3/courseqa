import os
import json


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


def get_total_characters(text):
    """
    计算文本总字符数
    """
    return len(text)


def get_average_length(paragraphs):
    """
    计算平均段落长度
    """
    if len(paragraphs) == 0:
        return 0.0
    total = sum(len(p) for p in paragraphs)
    return round(total / len(paragraphs), 2)


def check_empty_or_blank_text(content):
    """
    校验文件内容：
    文件存在但内容为空，或全是空格/空行/制表符
    """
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
                file.write("内容：\n")
                file.write(paragraph)
                file.write("\n")
                file.write("-" * 40)
                file.write("\n")
        return True
    except Exception as e:
        print(f"写入段落文件时发生错误：{e}")
        return False


def write_report_file(file_path, total_chars, num_paragraphs, longest_length, avg_length, report_path):
    """
    生成统计报告文件 report.txt
    """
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
        print(f"写入报告文件时发生错误：{e}")
        return False


def build_chunks(doc_name, paragraphs):
    """
    将段落列表转换为 chunk 列表。
    每个 chunk 包含:
        doc: 文档名
        pid: 段落编号
        text: 段落内容
        length: 段落字符数
        preview: 段落前若干个字符
        source_type: 文件类型，例如 "md"
    """
    chunks = []
    source_type = os.path.splitext(doc_name)[1].lstrip('.').lower()

    for pid, paragraph in enumerate(paragraphs, 1):
        chunk = {
            "doc": doc_name,
            "pid": pid,
            "text": paragraph,
            "length": len(paragraph),
            "preview": paragraph[:30],
            "source_type": source_type
        }
        chunks.append(chunk)
    return chunks


def dumps_chunk(chunk):
    """
    使用 json.dumps() 将 Python 字典转换为 JSON 字符串
    ensure_ascii=False: 保证中文正常显示
    sort_keys=True: 保证字段顺序一致，输出更稳定
    """
    return json.dumps(chunk, ensure_ascii=False, sort_keys=True)


def loads_chunk(json_text):
    """
    使用 json.loads() 将 JSON 字符串恢复为 Python 字典
    """
    return json.loads(json_text)


def preview_json_conversion(doc_name, paragraphs):
    """
    演示 json.dumps() 和 json.loads() 的最小用法
    只预览第一个 chunk
    """
    if not paragraphs:
        return

    first_chunk = build_chunks(doc_name, paragraphs)[0]

    json_text = dumps_chunk(first_chunk)
    restored_chunk = loads_chunk(json_text)

    print("第一个 chunk 的 JSON 表示：")
    print(json_text)
    print("恢复后的 Python 对象：")
    print(restored_chunk)
    print("-" * 50)


def write_chunks_jsonl(doc_name, paragraphs, output_path):
    """
    将段落写入 JSONL 文件
    一行一个 JSON 对象
    """
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        chunks = build_chunks(doc_name, paragraphs)

        with open(output_path, 'w', encoding='utf-8') as file:
            for chunk in chunks:
                json_line = dumps_chunk(chunk)
                file.write(json_line + '\n')

        return True
    except Exception as e:
        print(f"写入 JSONL 文件时发生错误：{e}")
        return False


def write_chunks_json(doc_name, paragraphs, output_path):
    """
    将段落写入普通 JSON 文件。
    文件内容是一个列表，列表中每个元素都是一个 chunk 字典。
    """
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        chunks = build_chunks(doc_name, paragraphs)

        with open(output_path, 'w', encoding='utf-8') as file:
            json.dump(chunks, file, ensure_ascii=False, indent=2, sort_keys=True)

        return True
    except Exception as e:
        print(f"写入 JSON 文件时发生错误：{e}")
        return False


def read_chunks_jsonl(input_path):
    """
    读取 JSONL 文件。
    要求：
    1. 一行一行读取文件
    2. 每一行都使用 json.loads() 转成 Python 字典
    3. 最终返回由多个 chunk 组成的列表
    """
    chunks = []
    try:
        with open(input_path, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                chunk = json.loads(line)
                chunks.append(chunk)
        return chunks
    except FileNotFoundError:
        print(f"错误：找不到 JSONL 文件 {input_path}")
        return []
    except Exception as e:
        print(f"读取 JSONL 文件时发生错误：{e}")
        return []


def write_all_chunks_jsonl(folder_path, output_path):
    """
    读取文件夹中的多个 .md 文件，并统一生成一个 chunks.jsonl 文件。

    要求：
    1. 每个 chunk 保存来源文档名
    2. pid 在每个文档内部重新编号
    3. 不同文档的 chunk 写在同一个 JSONL 文件中
    """
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        md_files = find_all_md_files(folder_path)
        all_count = 0

        with open(output_path, 'w', encoding='utf-8') as file:
            for file_path in md_files:
                content = read_md_file(file_path)
                if content is None:
                    continue

                if check_empty_or_blank_text(content):
                    continue

                paragraphs = split_paragraphs(content)
                if not paragraphs:
                    continue

                doc_name = os.path.basename(file_path)
                chunks = build_chunks(doc_name, paragraphs)

                for chunk in chunks:
                    json_line = dumps_chunk(chunk)
                    file.write(json_line + '\n')
                    all_count += 1

        return True, all_count
    except Exception as e:
        print(f"写入统一 JSONL 文件时发生错误：{e}")
        return False, 0


def get_user_input(prompt_text, default_path):
    """
    获取用户输入，回车则使用默认路径
    """
    user_input = input(f"{prompt_text} (默认: {default_path}): ").strip()
    return user_input if user_input else default_path


def find_all_md_files(folder_path):
    """
    遍历指定文件夹，返回所有 .md 文件的完整路径
    """
    md_files = []
    for filename in os.listdir(folder_path):
        if filename.lower().endswith('.md'):
            full_path = os.path.join(folder_path, filename)
            if os.path.isfile(full_path):
                md_files.append(full_path)
    return md_files


def print_result_summary(results):
    """
    在控制台输出处理结果摘要表
    """
    print(f"\n{'=' * 90}")
    print("处理结果摘要：")
    print(f"{'当前处理文档名':<20}{'段落总数':<12}{'输出文件保存路径':<40}{'写入是否成功':<12}")
    print(f"{'-' * 90}")

    for item in results:
        doc_name = item["doc_name"]
        num_paragraphs = item["num_paragraphs"]
        output_path = item["output_path"]
        is_success = "成功" if item["success"] else "失败"

        print(f"{doc_name:<20}{num_paragraphs:<12}{output_path:<40}{is_success:<12}")

    print(f"{'=' * 90}")


def process_single_md_file(file_path, output_root_dir):
    """
    处理单个 MD 文件：读取、拆分、统计、输出
    为每个文件生成独立结果：
        xxx_paras.txt
        xxx_report.txt
        xxx_chunks.jsonl
        xxx_chunks.json
    """
    file_name = os.path.splitext(os.path.basename(file_path))[0]
    doc_name = os.path.basename(file_path)

    paras_output_path = os.path.join(output_root_dir, f"{file_name}_paras.txt")
    report_path = os.path.join(output_root_dir, f"{file_name}_report.txt")
    chunks_output_path = os.path.join(output_root_dir, f"{file_name}_chunks.jsonl")
    chunks_json_output_path = os.path.join(output_root_dir, f"{file_name}_chunks.json")

    print(f"\n{'=' * 50}")
    print(f"开始处理文件：{file_path}")

    content = read_md_file(file_path)
    if content is None:
        return {
            "doc_name": doc_name,
            "num_paragraphs": 0,
            "output_path": output_root_dir,
            "success": False
        }

    if check_empty_or_blank_text(content):
        print("异常处理：文件存在，但内容为空或全是空白字符，无有效文本！")
        return {
            "doc_name": doc_name,
            "num_paragraphs": 0,
            "output_path": output_root_dir,
            "success": False
        }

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
        return {
            "doc_name": doc_name,
            "num_paragraphs": 0,
            "output_path": output_root_dir,
            "success": False
        }

    paras_success = write_formatted_paragraphs(paragraphs, paras_output_path)
    if paras_success:
        print(f"段落已成功写入：{paras_output_path}")
    else:
        print("段落写入失败。")

    report_success = write_report_file(
        file_path, total_chars, num_paragraphs, longest_length, avg_length, report_path
    )
    if report_success:
        print(f"统计报告已成功写入：{report_path}")
    else:
        print("报告文件写入失败。")

    preview_json_conversion(doc_name, paragraphs)

    chunks_success = write_chunks_jsonl(doc_name, paragraphs, chunks_output_path)
    if chunks_success:
        print(f"JSONL 数据已成功写入：{chunks_output_path}")
        print("说明：chunks.jsonl 中每一行都是一个合法 JSON。")

        restored_chunks = read_chunks_jsonl(chunks_output_path)
        print(f"已成功从 JSONL 文件读回 {len(restored_chunks)} 个 chunk。")
        if restored_chunks:
            print("读回的第一个 chunk：")
            print(restored_chunks[0])
    else:
        print("JSONL 数据写入失败。")

    json_success = write_chunks_json(doc_name, paragraphs, chunks_json_output_path)
    if json_success:
        print(f"JSON 数据已成功写入：{chunks_json_output_path}")
    else:
        print("JSON 数据写入失败。")

    overall_success = paras_success and report_success and chunks_success and json_success

    return {
        "doc_name": doc_name,
        "num_paragraphs": num_paragraphs,
        "output_path": output_root_dir,
        "success": overall_success
    }


def main():
    """
    批量处理 MD 文件
    """
    DEFAULT_FOLDER_PATH = r'D:\cxdownload\人机交互软件设计\实践\实践四\courseqa\data\md'
    DEFAULT_OUTPUT_ROOT = r'D:\cxdownload\人机交互软件设计\实践\实践四\courseqa\output'

    folder_path = get_user_input("请输入 MD 文件所在文件夹路径", DEFAULT_FOLDER_PATH)

    if not os.path.isdir(folder_path):
        print(f"异常提示：文件夹不存在 -> {folder_path}")
        return

    md_files = find_all_md_files(folder_path)
    if not md_files:
        print("异常提示：文件夹中未找到任何 .md 文件！")
        return

    print(f"共找到 {len(md_files)} 个 MD 文件，开始批量处理...")

    results = []
    for file_path in md_files:
        result = process_single_md_file(file_path, DEFAULT_OUTPUT_ROOT)
        results.append(result)

    merged_chunks_output_path = os.path.join(DEFAULT_OUTPUT_ROOT, "chunks.jsonl")
    merged_success, merged_count = write_all_chunks_jsonl(folder_path, merged_chunks_output_path)

    if merged_success:
        print(f"统一 JSONL 数据已成功写入：{merged_chunks_output_path}")
        print(f"共写入 {merged_count} 个 chunk。")
    else:
        print("统一 JSONL 数据写入失败。")

    print_result_summary(results)

    print(f"\n{'=' * 50}")
    print("批量处理完成！")


if __name__ == '__main__':
    main()