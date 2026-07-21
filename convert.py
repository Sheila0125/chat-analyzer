import re


def convert_wechat_format(input_file, output_file, year=2026):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    result = []
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # 匹配 [MM-DD HH:MM] 发送人 格式
        match = re.match(r'\[(\d{2})-(\d{2}) (\d{2}):(\d{2})\]\s+(.+)$', line)
        if match:
            month, day, hour, minute, sender = match.groups()
            new_header = f"{year}-{month}-{day} {hour}:{minute}:00 {sender}"
            result.append(new_header)
        else:
            # 消息内容直接保留
            result.append(line)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(result))

    print(f"✅ 转换完成！输出文件：{output_file}")


if __name__ == "__main__":
    convert_wechat_format("E:/Projects/tumifull.txt", "E:/Projects/tumifull_converted.txt")