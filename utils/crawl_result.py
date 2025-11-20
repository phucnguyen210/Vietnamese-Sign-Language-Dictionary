import requests
from lxml import html
import urllib.parse

def make_format(keyword):
    """Mã hóa từ khóa sang định dạng URL an toàn"""
    return urllib.parse.quote_plus(keyword.lower().strip())

def get_link(img_src):
    """
    Lấy ID video từ URL thumbnail của Vimeo.
    Input: "https://vumbnail.com/657533470.jpg"
    Output: "657533470"
    """
    try:
        # Tách URL bằng dấu /
        parts = img_src.split('/')
        # Lấy phần cuối: 657533470.jpg
        id_with_ext = parts[-1]
        # Tách phần ID bằng dấu chấm: 657533470
        vimeo_id = id_with_ext.split('.')[0]
        return vimeo_id
    except Exception as e:
        print(f"Lỗi khi tách ID: {e}")
        return None

def get_respond(keyword):
    print(f"--- Đang tìm kiếm: {keyword} ---")
    if not keyword:
        return None

    URL = "https://tudienngonngukyhieu.com/tu-ngu?keyword={}&phonetic=".format(
        make_format(keyword))
    print(f"URL: {URL}")

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7'
    }

    try:
        r = requests.get(url=URL, headers=headers, timeout=15)
        print(f"Status Code: {r.status_code}")

        if r.status_code != 200:
             print("Lỗi: Không truy cập được trang web đích.")
             return None

        tree = html.fromstring(r.content)

        ele_list = tree.xpath("//div[contains(@class, 'flex-col') and contains(@class, 'md:flex-row')]")
        print(f"Số kết quả tìm thấy (container): {len(ele_list)}")

        if not ele_list:
            print("Không tìm thấy container 'flex-col md:flex-row'.")
            return None

        for element in ele_list:
            img_tag_list = element.xpath('.//img[contains(@src, "vumbnail.com")]')
            
            if img_tag_list:
                img_tag = img_tag_list[0]
                img_src = img_tag.get('src')
                if img_src:
                    id_video = get_link(img_src)
                    if id_video:
                        print(f"--> Đã tìm thấy Vimeo ID: {id_video}")
                        # Trả về ID Vimeo (ví dụ: "657533470")
                        return id_video

        print("Không tìm thấy Video ID nào trong các kết quả.")
        return None

    except Exception as e:
        print(f"LỖI NGOẠI LỆ: {e}")
        return None

if __name__ == "__main__":
    print(get_respond("áo sơ mi"))