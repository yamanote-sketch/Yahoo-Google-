# === 準備（ライブラリインポート） ===
import gspread
from google.colab import auth
from google.auth import default
import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime

# === 「部品」となる関数を先に定義する ===
def get_stock_price(code):
  url = f'https://finance.yahoo.co.jp/quote/{code}'
  res = requests.get(url)
  soup = BeautifulSoup(res.text, 'html.parser')
  price_tag = soup.find('span', class_= 'StyledNumber__value__3rXW')
  if price_tag:
    return price_tag.text
  else:
    return None

# === メインの処理を行う関数を定義する ===
def record_stock_prices():
    # --- 関数の最初に、認証と設定読み込みを行う ---
    auth.authenticate_user()
    creds, _ = default()
    gc = gspread.authorize(creds)

    # ポイント1: settingシートから銘柄リストを読み込み、`codes`変数に入れる
    setting_sheet = gc.open('Python_AutoRecord').worksheet('setting')
    codes = setting_sheet.col_values(1)
    print(f"設定シートから {codes} を読み込みました。")

    # --- 取得した設定を使って、ループ処理を開始 ---
    price_list = []
    for code in codes:
        # ポイント2: ループの中のインデントを正しくする
        print(f'{code}の株価を取得中...')
        try:
            price = get_stock_price(code)
            if price is None:
                price = '取得失敗(None)'
        except Exception as e:
            print(f'{code}でエラーが発生しました: {e}')
            price = '取得失敗(Error)'

        # try-exceptの後で、必ずappendとsleepを実行する
        price_list.append(price)
        time.sleep(1)

    # --- ループが全て終わった後で、書き込み処理を行う ---
    # 結果を記録するシートを開き直す
    record_sheet = gc.open('Python_AutoRecord').sheet1

    # 日付の準備と、書き込む行データの作成
    today_str = datetime.now().strftime('%Y-%m-%d')
    new_row = [today_str] + price_list

    # 実際に書き込む
    record_sheet.append_row(new_row)
    print(f"{new_row}の書き込みが完了しました！") # f-stringの修正

# === ツールの実行 ===
record_stock_prices()
