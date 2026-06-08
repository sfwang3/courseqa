import json
import os


def read_md_file(file_path):
    """
    读取 Markdown 文件内容。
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
    """
    raw_paragraphs = text.split("\n\n")
    paragraphs = [p.strip() for p in raw_paragraphs if p.strip()]
    return paragraphs


def get_paragraph_stats(paragraphs):
    """
    统计段落信息。
    """
    num_paragraphs = len(paragraphs)
    longest_length = max((len(p) for p in paragraphs), default=0)
    return num_paragraphs, longest_length


def write_paragraphs_to_file(paragraphs, output_path):
    """
    将段落写入文件，每段前加编号。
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


def build_chunks(doc_name, paragraphs):
    """
    将段落列表转换为可持久化的 chunk 列表。
    每个 chunk 包含：doc, pid, text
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
    将 Python 字典转成 JSON 字符串。
    """
    return json.dumps(chunk, ensure_ascii=False, sort_keys=True)


def loads_chunk(json_text):
    """
    将 JSON 字符串恢复为 Python 字典。
    """
    return json.loads(json_text)


def write_chunks_jsonl(doc_name, paragraphs, output_path):
    """
    将段落写入 JSONL 文件。
    一行一个 JSON 对象。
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


def preview_json_conversion(doc_name, paragraphs):
    """
    演示 dumps / loads 的最小用法。
    只预览第一个段落。
    """
    if not paragraphs:
        return

    first_chunk = {
        "doc": doc_name,
        "pid": 1,
        "text": paragraphs[0]
    }

    json_text = dumps_chunk(first_chunk)
    restored_chunk = loads_chunk(json_text)

    print("第一个 chunk 的 JSON 表示：")
    print(json_text)
    print("恢复后的 Python 对象：")
    print(restored_chunk)
    print("-" * 50)


def main():
    file_path = 'data/md/example.md'
    paras_output_path = 'output/paras.txt'
    chunks_output_path = 'output/chunks.jsonl'

    content = read_md_file(file_path)
    if content is None:
        return

    print("文件前200个字符：")
    print(content[:200])
    print("-" * 50)

    paragraphs = split_paragraphs(content)
    num_paragraphs, longest_length = get_paragraph_stats(paragraphs)

    print(f"段落数：{num_paragraphs}")
    print(f"最长段落长度：{longest_length} 个字符")

    if num_paragraphs == 0:
        print("没有找到有效段落，未生成输出文件。")
        return

    paras_success = write_paragraphs_to_file(paragraphs, paras_output_path)
    if paras_success:
        print(f"段落文本已成功写入：{paras_output_path}")
    else:
        print("段落文本写入失败。")

    doc_name = os.path.basename(file_path)

    preview_json_conversion(doc_name, paragraphs)

    chunks_success = write_chunks_jsonl(doc_name, paragraphs, chunks_output_path)
    if chunks_success:
        print(f"JSONL 数据已成功写入：{chunks_output_path}")
        print("说明：chunks.jsonl 中每一行都是一个合法 JSON。")
    else:
        print("JSONL 数据写入失败。")


if __name__ == '__main__':
    main()