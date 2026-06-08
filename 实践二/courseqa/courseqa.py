import os

def read_and_print_md(file_path):
    """
    读取 .md 文件并打印前 200 个字符。
    """
    try:
        # 打开文件，读取内容
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        return content
        # 打印文件内容前 200 个字符
        print("文件前200个字符：")
        print(content[:200])  # 打印前200个字符

    except FileNotFoundError:
        print(f"错误：找不到文件 {file_path}")
        return None
    except Exception as e:
        print(f"发生错误：{e}")
        return None

def split_paragraphs(text):
    """
    将文本按空行拆分为段落列表，并过滤空段落
    """
    raw_paragraphs = text.split("\n\n")  # 按空行分段
    paragraphs = [p.strip() for p in raw_paragraphs if p.strip()]
    return paragraphs


def analyze_paragraphs(paragraphs):
    """
    输出段落数、最长段落长度，并打印每个段落内容
    """
    num_paragraphs = len(paragraphs)
    if num_paragraphs == 0:
        print("没有找到有效段落。")
        return

    longest_length = max(len(p) for p in paragraphs)
    print(f"段落数: {num_paragraphs}")
    print(f"最长段落长度: {longest_length} 个字符")
    print("\n每个段落内容：")
    for i, p in enumerate(paragraphs, 1):
        print(f"段落 {i}: {p}\n")




def main():
    # 定义文件路径，注意文件路径应包含实际的 .md 文件
    file_path = 'D:/cxdownload/人机交互软件设计/实践二/courseqa/data/md/example.md'

    # 调用函数读取并打印文件内容
    content = read_and_print_md(file_path)
    if content:
        # 2️⃣ 打印文件前200个字符
        print("文件前200个字符：")
        print(content[:200])
        print("-" * 50)

        # 3️⃣ 按空行拆分段落
        paragraphs = split_paragraphs(content)

        # 4️⃣ 分析段落
        analyze_paragraphs(paragraphs)

        # 调用扩展统计函数
        if paragraphs:  # 有有效段落时才执行扩展统计
            analyze_extended_stats(paragraphs, content)

def calculate_paragraph_stats(paragraphs):
    """计算最短段落长度、总字符数、平均每段字符数"""
    num_paragraphs = len(paragraphs)
    shortest_length = min(len(p) for p in paragraphs)
    total_chars = sum(len(p) for p in paragraphs)
    avg_chars = round(total_chars / num_paragraphs, 2)
    return shortest_length, total_chars, avg_chars

def calculate_line_stats(content):
    """计算总行数、非空行数"""
    all_lines = content.split('\n')
    total_lines = len(all_lines)
    non_empty_lines = sum(1 for line in all_lines if line.strip())
    return total_lines, non_empty_lines

def analyze_extended_stats(paragraphs, content):
    """实现详细统计、最长段落输出、长度排行榜"""
    num_paragraphs = len(paragraphs)
    longest_length = max(len(p) for p in paragraphs)

    #统计最短段落长度、总字符数、平均每段字符数、总行数、非空行数
    shortest_length, total_chars, avg_chars = calculate_paragraph_stats(paragraphs)
    total_lines, non_empty_lines = calculate_line_stats(content)
    
    print("="*60)
    print("统计:")
    print(f"最短段落长度: {shortest_length} 个字符")
    print(f"所有段落总字符数: {total_chars} 个字符")
    print(f"平均每段字符数: {avg_chars} 个字符")
    print(f"文本总行数: {total_lines} 行")
    print(f"文本非空行数: {non_empty_lines} 行")

    #找出并输出最长段落全部内容
    print("\n最长段落内容:")
    longest_paragraphs = [p for p in paragraphs if len(p) == longest_length]
    for i, p in enumerate(longest_paragraphs, 1):
        print(f"最长段落 {i}（长度 {longest_length}）：")
        print(p)
        print("-"*40)

    #输出段落长度排行榜
    print("\n段落长度排行榜（从长到短）:")
    paragraph_info = [(i+1, len(p), p) for i, p in enumerate(paragraphs)]
    sorted_paragraphs = sorted(paragraph_info, key=lambda x: (-x[1], x[0]))
    for rank, (origin_idx, length, p) in enumerate(sorted_paragraphs, 1):
        print(f"排名 {rank} | 原始段落 {origin_idx} | 长度 {length} 字符：")
        print(p[:50] + "..." if len(p) > 50 else p)
        print("-"*30)

if __name__ == '__main__':
    main()