import pandas as pd
import re
import requests
import time

# ================= 配置区域 =================
# 1. 你的 Excel 文件名 (请确保文件在当前目录下)
EXCEL_FILE = '企业微博爬虫（测试版）.xlsx' 
# 2. Excel 中对应的列名 (根据你的截图完全一致)
COL_NAME = '公司名称'
COL_LINK = '微博链接'
# 3. 输出文件名
OUTPUT_TXT = 'user_id_list.txt'
# ===========================================

def get_uid(url):
    """
    智能提取 UID
    """
    if not isinstance(url, str):
        return None
    
    # 清理空格和无关字符
    url = url.strip()
    
    # 过滤掉 Excel 里的无效数据
    if url in ['无数据', '-', '', 'nan'] or 'http' not in url:
        return None

    # === 策略 1: 直接正则提取纯数字 UID (针对你截图中的情况) ===
    # 匹配: weibo.com/123456... 或 weibo.com/u/123456...
    # 这里的 \d{10} 表示匹配10位数字，防误判
    match_direct = re.search(r'weibo\.com/(?:u/)?(\d{10,})', url)
    if match_direct:
        return match_direct.group(1)

    # === 策略 2: 如果策略1没取到，可能是个性域名 (如 weibo.com/leijun)，需要联网查 ===
    print(f"   -> 发现个性化域名，正在联网解析: {url} ...")
    try:
        # 转为移动端链接解析
        m_url = url.replace('weibo.com', 'm.weibo.cn').replace('www.', '')
        headers = {
            'User-Agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.51 Mobile Safari/537.36',
            # 注意：如果有些企业主页无法访问，可能需要在此填入 Cookie
        }
        resp = requests.get(m_url, headers=headers, timeout=5)
        
        # 尝试从源码中找 uid 或 id
        uid_match = re.search(r'"uid":\s*"(\d+)"', resp.text)
        if not uid_match:
             uid_match = re.search(r'"id":\s*(\d+),', resp.text)
        
        if uid_match:
            print(f"   -> 解析成功: {uid_match.group(1)}")
            time.sleep(1) # 礼貌延时
            return uid_match.group(1)
            
    except Exception as e:
        print(f"   -> 解析失败: {e}")

    return None

def main():
    print(f"正在读取 {EXCEL_FILE} ...")
    try:
        df = pd.read_excel(EXCEL_FILE)
    except Exception as e:
        print(f"读取Excel失败: {e}")
        return

    # 简单清洗列名（去除可能存在的空格）
    df.columns = [c.strip() for c in df.columns]

    results = []
    success_count = 0

    print("开始提取...")
    for index, row in df.iterrows():
        name = row.get(COL_NAME)
        link = row.get(COL_LINK)
        
        # 获取 UID
        uid = get_uid(link)
        
        if uid:
            # 格式化为：ID 昵称
            line = f"{uid} {name}"
            results.append(line)
            success_count += 1
            print(f"[{index+1}] {name} -> {uid}")
        else:
            # 仅在有链接但提取失败时打印
            if isinstance(link, str) and 'http' in link:
                print(f"[{index+1}] {name} -> 提取失败 (链接: {link})")

    # 保存结果
    with open(OUTPUT_TXT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(results))

    print("="*30)
    print(f"处理完成！成功提取: {success_count} 个")
    print(f"请检查生成的文件: {OUTPUT_TXT}")
    print("确认无误后，将 config.json 中的 user_id_list 修改为该文件名即可。")

if __name__ == '__main__':
    main()