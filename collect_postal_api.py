# -*- coding: utf-8 -*-
"""
公開APIから住所データを取得してCSV/Excel化するサンプル。

郵便番号を入力として、ZipCloud APIから住所情報を取得します。
APIに接続できない場合でもサンプルの動作確認ができるよう、最低限の
フォールバックデータを用意しています。
"""

import sys
import time
from pathlib import Path

import pandas as pd
import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw" / "postal_codes.csv"
OUT_DIR = BASE / "output"
OUT_CSV = OUT_DIR / "postal_addresses.csv"
OUT_XLSX = OUT_DIR / "postal_addresses.xlsx"
OUT_REPORT = OUT_DIR / "api_report.txt"

API_URL = "https://zipcloud.ibsnet.co.jp/api/search"
REQUEST_INTERVAL = 0.3
TIMEOUT = 10

FALLBACK = {
    "1000001": ("東京都", "千代田区", "千代田"),
    "1500002": ("東京都", "渋谷区", "渋谷"),
    "5300001": ("大阪府", "大阪市北区", "梅田"),
    "4600002": ("愛知県", "名古屋市中区", "丸の内"),
    "6048006": ("京都府", "京都市中京区", "下丸屋町"),
}


def fetch_address(zipcode: str) -> tuple[dict, str]:
    try:
        res = requests.get(API_URL, params={"zipcode": zipcode}, timeout=TIMEOUT)
        res.raise_for_status()
        data = res.json()
        results = data.get("results") or []
        if not results:
            return {}, "not_found"
        item = results[0]
        return {
            "prefecture": item.get("address1", ""),
            "city": item.get("address2", ""),
            "town": item.get("address3", ""),
            "kana": " ".join(filter(None, [item.get("kana1", ""), item.get("kana2", ""), item.get("kana3", "")])),
        }, "api"
    except Exception:
        pref, city, town = FALLBACK.get(zipcode, ("", "", ""))
        if pref:
            return {"prefecture": pref, "city": city, "town": town, "kana": ""}, "fallback"
        return {}, "failed"


def main():
    if not RAW.exists():
        raise SystemExit(f"入力ファイルが見つかりません: {RAW}")

    source = pd.read_csv(RAW, dtype=str)
    rows = []
    for _, row in source.iterrows():
        zipcode = str(row["zipcode"]).zfill(7)
        address, source_type = fetch_address(zipcode)
        rows.append({
            "zipcode": zipcode,
            "label": row["label"],
            "prefecture": address.get("prefecture", ""),
            "city": address.get("city", ""),
            "town": address.get("town", ""),
            "kana": address.get("kana", ""),
            "source": source_type,
        })
        time.sleep(REQUEST_INTERVAL)

    result = pd.DataFrame(rows)

    OUT_DIR.mkdir(exist_ok=True)
    result.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    result.to_excel(OUT_XLSX, index=False)

    report = f"""APIデータ収集レポート
====================================
- 入力件数      : {len(source)} 件
- API取得       : {(result['source'] == 'api').sum()} 件
- フォールバック : {(result['source'] == 'fallback').sum()} 件
- 取得失敗      : {(result['source'] == 'failed').sum()} 件
- 出力CSV       : {OUT_CSV.name}
- 出力Excel     : {OUT_XLSX.name}
"""
    OUT_REPORT.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
